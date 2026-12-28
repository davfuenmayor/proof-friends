// Local mobile regression checks. No cloud credentials required.
const { chromium } = require('playwright')
const { readFileSync } = require('node:fs')
const assert = require('node:assert/strict')

async function check(browser, role, width = 375) {
  const page = await browser.newPage({
    viewport: { width, height: 720 }, hasTouch: true, isMobile: true
  })
  page.setDefaultTimeout(5000)
  const html = readFileSync('sprite/index.html', 'utf8').replace('data-role="guest"', 'data-role="' + role + '"')
  let ready = false, refreshed = false, chatRequests = 0
  const info = {
    space: 'math-friends', host: 'Katherine', guest: 'Ada',
    members: ['Ada', 'Chris'],
    guests: [{ name: 'Ada Lovelace', login: 'ada', state: 'configured' }],
    provers: [{ engine: 'isabelle', version: 'Isabelle2026', provider: 'fly' },
      { engine: 'lean', version: '4.26.0', provider: 'hetzner' }],
    sharing: { state: 'not_synced' }
  }
  const guests = info.guests
  if (role === "host") info.guests = []
  const uploads = []
  await page.route('**/*', route => {
    const req = route.request()
    switch (new URL(req.url()).pathname) {
      case '/': return route.fulfill({ contentType: 'text/html', body: html })
      case "/workspace.js": return route.fulfill({ path: "sprite/workspace.js", contentType: "text/javascript" })
      case "/workspace.css": return route.fulfill({ path: "sprite/workspace.css", contentType: "text/css" })
      case '/welcome.png': return route.fulfill({ path: 'examples/assets/ProofFriends.png', contentType: 'image/png' })
      case '/api/location': chatRequests++; return route.fulfill({ status: ready ? 200 : 503, json: {} })
      case '/space-info': return route.fulfill({ json: info })
      case '/workspace.zip':
        assert.equal(req.method(), 'POST')
        assert.equal(req.headers()['x-pf-restore'], '1')
        return route.fulfill({ json: 'Workspace restored.' })
      case '/refresh-shared':
        refreshed = true
        info.sharing = { state: 'ready', files: ['Edited.lean', 'Proof notes.livemd'], edited: ['Edited.lean'] }
        return route.fulfill({ status: 204 })
      case '/space/people.json': return route.fulfill({ json: ['ada', 'chris'] })
      case '/space/ada.txt': return route.fulfill({ body: 'ProofFriends chat: https://ada.example/\nUsername: ada\nPassword: example\n' + 'Long invitation\n'.repeat(30) })
      case '/tokens': return route.fulfill({ json: [{ kind: 'AI provider', id: 'ade345ab', purpose: 'openrouter' }] })
      case '/upload':
        uploads.push(req.postData())
        return route.fulfill({ status: 201, json: 'saved' })
      default: return route.fulfill({ json: [] })
    }
  })
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: { writeText: async text => { window.copied = text } } })
    const delay = window.setTimeout
    window.setTimeout = (f, ms) => delay(f, ms === 1000 ? 1 : ms)
  })
  await page.goto('https://pf.example/')
  await page.waitForSelector('#welcome')
  await page.locator('#welcome img').evaluate(image => image.decode())
  await page.getByText(role === 'guest' ? 'Welcome, Ada!' : 'Welcome, Katherine!').waitFor()
  if (role === 'guest') assert.match(await page.innerText('#welcome'), /Katherine.*math-friends.*Isabelle and Lean/s)
  if (role === 'guest') {
    info.sharing = { state: 'ready', files: Array.from({length: 20}, (_, i) => 'File' + i + '.lean') }
    await page.tap('#explore')
    await page.waitForSelector('#provers li')
    await page.waitForSelector('#isabelle-lesson')
    await page.waitForSelector('#shared-files-list li')
    assert(await page.locator('#math-title').evaluate(title => {
      const box = title.getBoundingClientRect()
      return box.top >= document.querySelector('#space-panel .panel-title').getBoundingClientRect().bottom && box.bottom <= innerHeight
    }))
    const examples = page.locator('#math-tools details')
    assert.equal(await examples.count(), 6)
    assert.equal(await page.locator('#math-tools a[target="_blank"]').count(), 4)
    for (const example of await examples.all()) {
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
    await page.tap('#copy-invite-request')
    assert.equal(await page.evaluate(() => window.copied), await page.textContent('#first-invite'))
    info.guests = guests
  }
  assert.equal(chatRequests, 0)
  assert.equal(await page.getAttribute('iframe', 'src'), null)
  await page.tap('#begin')
  assert(await page.isHidden('#welcome'))
  await page.waitForSelector('#retry')
  await page.tap('#help')
  assert.equal(await page.getAttribute('#workspace a', 'href'), '/workspace.zip')
  page.once('dialog', dialog => dialog.accept())
  await page.setInputFiles('#archive', { name: 'workspace.zip', mimeType: 'application/zip', buffer: Buffer.from('zip') })
  await page.getByText('Workspace restored.').waitFor()
  await page.tap('[data-close="guide"]')
  ready = true
  await page.tap('#retry')
  await page.waitForSelector('iframe[src^="/chat/"]')
  assert(await page.isHidden('#startup'))
  const checks = chatRequests
  const chat = page.frames()[1]
  await chat.evaluate(() => window.draft = 'unsent')
  await page.tap('#help')
  await page.getByRole('button', { name: 'Show welcome page' }).tap()
  await page.waitForSelector('#welcome')
  assert(await page.isHidden('iframe'))
  assert(await page.isHidden('#guide'))
  await page.waitForSelector('#copy-invite-request', {state:'hidden'})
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
    await page.tap('#space-details')
    assert.deepEqual(await page.locator('iframe').boundingBox(), rect)
    assert.equal(await page.getAttribute('#space-details', 'aria-expanded'), 'true')
    await page.waitForSelector('#provers li')
    assert.match(await page.innerText('#provers'), /Isabelle2026 · Fly.*Lean 4.26.0 · Hetzner/s)
    assert(!refreshed)
    await page.tap('#refresh')
    await page.waitForSelector('a[href="/published/shared/Edited.lean"]')
    assert.match(await page.innerText('#shared-files-list'), /Local changes/)
    assert.equal(await page.getByText('Open in Livebook').getAttribute('href'),
      '/notebook.html#shared/Proof%20notes.livemd')
    await page.keyboard.press('Escape')
    assert(await page.isHidden('#space-panel'))
    await page.reload()
    await page.waitForSelector('iframe[src]')
    assert(await page.isHidden('#welcome'))
    info.provers = []
    await page.tap('#home')
    await page.getByText('Ask your host to connect', { exact: false }).first().waitFor()
    await page.tap('#begin')
    await page.tap('#space-details')
    await page.getByText('No remote prover configured yet.').waitFor()
    assert(await page.isHidden('#isabelle-lesson'))
    assert(await page.isVisible('#math-tools'))
    return
  }
  info.progress = 'Setting up a workspace…'
  await page.tap('#space-details')
  await page.waitForSelector('#progress')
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
  assert.deepEqual(uploads, [key, key, 'token'])
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
}

async function main() {
  const browser = await chromium.launch()
  try {
    for (const role of ['guest', 'host']) await check(browser, role)
    await check(browser, 'guest', 1280)
    console.log('Workspace interface checks passed')
  } finally {
    await browser.close()
  }
}
main().catch(error => { console.error(error); process.exitCode = 1 })
