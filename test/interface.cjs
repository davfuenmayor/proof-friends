// Local mobile regression checks. No cloud credentials required.
const { chromium } = require('playwright')
const { readFileSync } = require('node:fs')
const assert = require('node:assert/strict')

async function check(browser, role, width = 375) {
  const page = await browser.newPage({
    viewport: { width, height: 720 }, hasTouch: true, isMobile: true
  })
  page.setDefaultTimeout(5000)
  let html = readFileSync('sprite/index.html', 'utf8').replace('data-role="guest"', 'data-role="' + role + '"')
  html = html.replace('<body ', '<body data-workspace="first" ')
  let ready = false, refreshed = false, chatRequests = 0, sessions = [{ id: 'ses_latest' }]
  const info = {
    space: 'math-friends', host: 'Katherine', guest: 'Ada',
    members: ['Ada', 'Chris'],
    guests: [{ name: 'Ada Lovelace', login: 'ada', state: 'configured' }],
    provers: [{ engine: 'isabelle', version: 'Isabelle2026', provider: 'fly' },
      { engine: 'lean', version: '4.26.0', provider: 'hetzner' }],
    sharing: { state: 'not_synced' }
  }
  async function importFiles() {
    await page.tap('#list-files')
    await page.setInputFiles('#files', ['Example.lean', 'Proof notes.thy'].map(name =>
      ({ name, mimeType: 'text/plain', buffer: Buffer.from('proof') })))
    await page.locator('#recent-files').getByText('Imported 2 files').waitFor()
  }
  const uploads = [], tokens = []
  await page.route('**/*', route => {
    const req = route.request()
    switch (new URL(req.url()).pathname) {
      case '/': return route.fulfill({ contentType: 'text/html', body: html })
      case "/workspace.js": return route.fulfill({ path: "sprite/workspace.js", contentType: "text/javascript" })
      case "/workspace.css": return route.fulfill({ path: "sprite/workspace.css", contentType: "text/css" })
      case '/brand.png': return route.fulfill({ path: 'sprite/brand-' + role + '.png', contentType: 'image/png' })
      case '/welcome.png': return route.fulfill({ path: 'examples/assets/ProofFriends.png', contentType: 'image/png' })
      case '/api/location': chatRequests++; return route.fulfill({ status: ready ? 200 : 503, json: {} })
      case '/api/session': {
        const query = new URL(req.url()).searchParams
        assert.equal(query.get('directory'), '/workspace/projects')
        assert.equal(query.get('parentID'), 'null')
        assert.equal(query.get('archived'), 'false')
        assert.equal(query.get('order'), 'desc')
        assert.equal(query.get('limit'), '1')
        return route.fulfill({ json: { data: sessions } })
      }
      case '/space-info': return route.fulfill({ json: info })
      case '/workspace.zip':
        assert.equal(req.method(), 'POST')
        assert.equal(req.headers()['x-pf-restore'], '1')
        return route.fulfill({ json: 'Workspace restored.' })
      case '/refresh-shared':
        refreshed = true
        info.sharing = { state: 'ready', files: ['Edited.lean', 'Proof notes.livemd', 'Paper.pdf'], edited: ['Edited.lean'],
          folders: { Foundations: { count: 240, edited: 2 }, Notes: { count: 1, edited: 0 } } }
        return route.fulfill({ status: 204 })
      case '/space/people.json': return route.fulfill({ json: ['ada', 'chris'] })
      case '/space/ada.txt': return route.fulfill({ body: 'ProofFriends chat: https://ada.example/\nUsername: ada\nPassword: example\n' + 'Long invitation\n'.repeat(30) })
      case '/tokens': return route.fulfill({ json: [{ kind: 'AI provider', id: 'ade345ab', purpose: 'openrouter' }] })
      case '/files': return route.fulfill({ json: uploads.map(n => 'uploads/' + n) })
      case '/share': {
        const { names, action } = req.postDataJSON()
        assert.equal(req.headers()['x-pf-share'], '1')
        if (action === 'publish') info.sharing.edited = []
        if (action === 'copy') return route.fulfill({ status: 409, json: { conflicts: [names[0]], replaceable: false } })
        return route.fulfill({ json: { published: names } })
      }
      case '/upload':
        if (!req.headers()['x-pf-token']) {
          const name = decodeURIComponent(req.headers()['x-pf-name'])
          uploads.push(name)
          return route.fulfill({ status: 201, json: name })
        }
        tokens.push(req.postData())
        return route.fulfill({ status: 201, json: 'saved' })
      default: return route.fulfill({ json: [] })
    }
  })
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: { writeText: async text => { window.copied = text } } })
    const delay = window.setTimeout
    window.setTimeout = (f, ms) => delay(f, ms === 1000 ? 1 : ms)
  })
  if (role === 'host') await page.addInitScript(() => {
    if (!localStorage.getItem('pf-welcome')) localStorage.setItem('pf-welcome', '1')
  })
  await page.goto('https://pf.example/')
  assert(await page.locator('#home img').evaluate(img => img.naturalWidth > 0))
  await page.waitForSelector('#welcome')
  assert.deepEqual(await page.locator('.capabilities dt').evaluateAll(labels =>
    labels.map(label => label.firstChild.textContent)), [
    'Lean 4', 'Isabelle', 'Rocq', 'HOL4', 'Agda', 'SageMath', 'OSCAR',
    'Clingo', 'egglog', 'SWI-Prolog', 'Rudof', 'Julia'
  ])
  assert.match(await page.innerText('.capabilities'), /BYOM.*Bring Your Own Machine/s)
  assert.equal(await page.locator('.capabilities a[href$="_elixir"]').count(), 5)
  assert.equal(await page.locator('.capabilities dd a[href$=".livemd"]').count(), 5)
  await page.locator('#welcome img').evaluate(image => image.decode())
  await page.getByText(role === 'guest' ? 'Welcome, Ada!' : 'Welcome, Katherine!').waitFor()
  if (role === 'guest') assert.match(await page.innerText('#welcome'), /Katherine.*math-friends.*Isabelle and Lean/s)
  if (role === 'guest') {
    assert.deepEqual(await page.locator('nav button:visible').allTextContents(), ['Space', 'Files', 'Explore', 'Help'])
    await page.tap('#explore')
    await page.waitForSelector('#math-title')
    assert(await page.isHidden('#space-panel'))
    assert.equal(await page.getAttribute('#explore-menu', 'aria-expanded'), 'true')
    assert(await page.isVisible('#isabelle-lesson'))
    assert.equal(await page.locator('#shared-files-list li').count(), 0)
    const examples = page.locator('#math-tools details')
    const notebooks = examples.locator('a[href^="/notebook.html#examples/logic/"]')
    assert.equal(await notebooks.count(), 10)
    for (const book of await notebooks.all()) {
      const path = (await book.getAttribute('href')).split('#')[1]
      const source = readFileSync(path, 'utf8')
      assert.match(source, /Elixir\.KinoLoge\.SourceCell/)
      assert.doesNotMatch(source, /KinoLoge\.Cell|Loge\.run/)
      assert.equal(await book.getAttribute('target'), '_blank')
    }
    for (const example of await page.locator('#math-tools details:not([data-book])').all()) {
      await example.locator('summary').tap()
      await example.getByRole('button', { name: 'Copy question' }).tap()
      assert.equal(await page.evaluate(() => window.copied), await example.locator('p').textContent())
      await example.locator('summary').tap()
    }
    await page.keyboard.press('Escape')
    assert(await page.isVisible('#welcome'))
    assert(!refreshed)
  } else {
    assert(await page.isHidden('#explore'))
    assert(await page.isHidden('#explore-menu'))
    assert.equal(await page.innerText('#begin'), 'Open administration chat')
    assert.match(await page.innerText('#welcome-hint'), /who you’d like to invite/)
  }
  assert.equal(chatRequests, 0)
  assert.equal(await page.getAttribute('iframe', 'src'), null)
  await page.tap('#begin')
  assert(await page.isHidden('#welcome'))
  await page.waitForSelector('#retry')
  await page.tap('#help')
  assert.equal(await page.getAttribute('#workspace a', 'href'), '/workspace.zip')
  assert.match(await page.innerText('#workspace-scope'), role === 'host'
    ? /Sprites and cloud tokens, SSH keys and guest invitations separately/
    : /prover credentials are excluded/)
  page.once('dialog', dialog => dialog.accept())
  await page.setInputFiles('#archive', { name: 'workspace.zip', mimeType: 'application/zip', buffer: Buffer.from('zip') })
  await page.getByText('Workspace restored.').waitFor()
  await page.tap('[data-close="guide"]')
  ready = true
  await page.tap('#retry')
  await page.waitForSelector('iframe[src^="/chat/"]')
  assert.equal(new URL(await page.getAttribute('iframe', 'src'), page.url()).searchParams.get('session'), 'ses_latest')
  assert(await page.isHidden('#startup'))
  const checks = chatRequests
  const chat = page.frames()[1]
  await chat.evaluate(() => window.draft = 'unsent')
  await page.tap('#help')
  await page.getByRole('button', { name: 'Show welcome page' }).tap()
  await page.waitForSelector('#welcome')
  assert(await page.isHidden('iframe'))
  assert(await page.isHidden('#guide'))
  await page.tap('#begin')
  assert(await page.isVisible('iframe'))
  assert.equal(await chat.evaluate(() => window.draft), 'unsent')
  assert.equal(chatRequests, checks)
  const apps = page.locator('nav a:visible')
  assert.deepEqual(await apps.allTextContents(), role === 'guest'
    ? ['Terminal ↗', 'Editor ↗', 'Livebook ↗'] : ['Terminal ↗'])
  assert(await apps.evaluateAll(links => links.every(link =>
    link.target === '_blank' && link.rel === 'noopener' &&
    link.offsetTop === links[0].offsetTop && link.getBoundingClientRect().right <= innerWidth)))
  if (role === 'guest') {
    const rect = await page.locator('iframe').boundingBox()
    await page.tap('#explore-menu')
    const group = page.locator('details[data-book="groups"]')
    await group.locator('summary').tap()
    await group.getByText('Ask assistant').tap()
    assert.equal(await page.evaluate(() => window.copied), await group.locator('p').textContent())
    assert.equal(await chat.evaluate(() => window.draft), 'unsent')
    assert(await page.isHidden('#math-tools'))
    await importFiles()
    assert(await page.isVisible('#share-hint'))
    await page.getByText('Share both').tap()
    await page.getByText('Share with space').tap()
    await page.getByText('Keep both', { exact: true }).tap()
    await page.getByText('View shared copy').first().waitFor()
    assert.equal(await page.locator('.share-confirm').count(), 0)
    assert.equal(await page.locator('#files-list .recent').count(), 2)
    await page.setInputFiles('#files', { name: 'Paper.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF') })
    await page.locator('#recent-files').getByText('Imported 1 file').waitFor()
    assert.equal(await page.locator('#files-list').getByText('Paper.pdf', { exact: true }).getAttribute('href'), '/view/uploads/Paper.pdf')
    const paper = page.locator('#files-list li').filter({ hasText: 'Paper.pdf' })
    await paper.getByRole('button', { name: 'Share', exact: true }).tap()
    await page.getByText('Share with space').tap()
    await page.getByText('Keep both', { exact: true }).tap()
    assert.equal(await paper.getByText('View shared copy').getAttribute('href'), '/view/shared/Paper.pdf')
    await page.tap('#space-details')
    assert.deepEqual(await page.locator('iframe').boundingBox(), rect)
    assert.equal(await page.getAttribute('#space-details', 'aria-expanded'), 'true')
    await page.waitForSelector('#provers li')
    assert.match(await page.innerText('#provers'), /Isabelle2026 · Fly.*Lean 4.26.0 · Hetzner/s)
    assert(!refreshed)
    await page.tap('#refresh')
    await page.waitForSelector('a[href="/published/shared/Edited.lean"]')
    const rows = await page.locator('#shared-files-list li').allTextContents()
    assert.equal(rows.length, 5)
    assert.deepEqual(rows.slice(0, 2), ['Foundations/ · 240 files · 2 changed locally', 'Notes/ · 1 file'])
    assert.match(rows[2], /Local changes/)
    assert.match(await page.innerText('#shared-files-status'), /Published in this space/)
    assert.equal(await page.locator('#shared-files-list a[href^="/download/"]').count(), 3)
    assert.equal(await page.locator('#shared-files-list').getByText('Paper.pdf', { exact: true }).getAttribute('href'), '/view/shared/Paper.pdf')
    assert.equal(await page.locator('#shared-files-list').getByText('Open in Editor ↗').count(), 2)
    assert.equal(await page.locator('#shared-files-list').getByText('Open in Livebook').getAttribute('href'),
      '/notebook.html#shared/Proof%20notes.livemd')
    await page.getByText('Publish changes', { exact: true }).filter({ visible: true }).tap()
    await page.getByText('Publish', { exact: true }).tap()
    await page.locator('#shared-files-list').getByText('Publish changes').waitFor({ state: 'hidden' })
    await page.keyboard.press('Escape')
    assert(await page.isHidden('#space-panel'))
    await page.reload()
    await page.waitForSelector('iframe[src]')
    assert(await page.isHidden('#welcome'))
    info.provers = []
    await page.tap('#home')
    await page.getByText('No remote prover is connected', { exact: false }).first().waitFor()
    await page.tap('#begin')
    await page.tap('#space-details')
    await page.getByText('No remote prover configured yet.').waitFor()
    assert(await page.isHidden('#math-tools'))
    await page.getByRole('button', { name: 'Explore', exact: true }).tap()
    assert(await page.isHidden('#space-panel'))
    assert(await page.isVisible('#math-tools'))
    assert.match(await page.innerText('#math-tools'), /Bring Your Own Machine.*Lean or Isabelle/s)
    assert(await page.isHidden('#isabelle-lesson'))
    await page.tap('[data-close="math-tools"]')
    assert(await page.isHidden('#math-tools'))
    assert(await page.isVisible('iframe'))
    return
  }
  sessions = []
  await page.reload()
  await page.waitForSelector('iframe[src]')
  assert.equal(new URL(await page.getAttribute('iframe', 'src'), page.url()).searchParams.get('session'), null)
  assert(await page.isHidden('#welcome'))
  const previous = chatRequests
  html = html.replace('data-workspace="first"', 'data-workspace="replacement"')
  await page.reload()
  await page.waitForSelector('#welcome')
  assert.equal(chatRequests, previous)
  await page.tap('#begin')
  await page.waitForSelector('iframe[src]')
  info.progress = 'Setting up a workspace…'
  info.sharing = { state: 'ready', files: ['Paper.pdf'], folders: { Notes: { count: 3, edited: 0 } } }
  await page.tap('#space-details')
  await page.waitForSelector('#progress')
  assert.equal(await page.locator('#shared-files-list li').first().innerText(), 'Notes/ · 3 files')
  assert.equal(await page.locator('#shared-files-list').getByText('Paper.pdf', { exact: true }).getAttribute('href'), '/view/shared/Paper.pdf')
  assert.equal(await page.locator('#shared-files-list a[href^="/download/"]').count(), 1)
  assert.match(await page.innerText('#progress'), /Setting up/)
  assert.match(await page.innerText('#guests'), /Ada Lovelace.*configured/)
  await page.tap('#space')
  await page.getByRole('button', { name: 'Ada Lovelace (@ada)' }).tap()
  for (const [label, expected] of [['link', 'https://ada.example/'], ['username', 'ada'], ['password', 'example']]) {
    await page.getByText('Copy ' + label, { exact: true }).tap()
    assert.equal(await page.evaluate(() => window.copied), expected)
  }
  await page.waitForSelector('#copy')
  assert(await page.evaluate(() => document.querySelector('#copy').getBoundingClientRect().bottom
    <= document.querySelector('#invites').getBoundingClientRect().bottom))
  await page.tap('#secret')
  await page.getByText('OpenRouter', { exact: false }).filter({ visible: true }).first().waitFor()
  await page.selectOption('#kind', 'SSH key')
  const key = '-----BEGIN OPENSSH PRIVATE KEY-----\ntest\n-----END OPENSSH PRIVATE KEY-----'
  await page.fill('#key-text', key)
  await page.tap('#credential button')
  await page.waitForSelector('#credential button:enabled')
  await page.setInputFiles('#key-file', { name: 'id_ed25519', mimeType: 'text/plain', buffer: Buffer.from(key) })
  await page.tap('#credential button')
  await page.waitForSelector('#credential button:enabled')
  await page.selectOption('#kind', 'Fly')
  await page.fill('#value', ' token ')
  await page.tap('#credential button')
  await page.waitForSelector('#credential button:enabled')
  assert.deepEqual(tokens, [key, key, 'token'])
  await importFiles()
  assert(await page.isHidden('#share-hint'))
  assert.equal(await page.locator('#file-panel').getByRole('button', { name: /Share/ }).count(), 0)
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
}

async function main() {
  const browser = await chromium.launch()
  try {
    for (const role of ['guest', 'host']) await check(browser, role)
    for (const role of ['guest', 'host']) await check(browser, role, 1280)
    console.log('Workspace interface checks passed')
  } finally {
    await browser.close()
  }
}
main().catch(error => { console.error(error); process.exitCode = 1 })
