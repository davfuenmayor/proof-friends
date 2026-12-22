// Use a disposable workspace. This sends a real model request and may incur charges.
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { chromium, request } = require('playwright')

async function pilot(browser, login) {
  const url = login.match(/^ProofFriends chat: (https:\/\/\S+)/m)[1]
  const username = login.match(/^Username: (\S+)/m)[1]
  const password = login.match(/^Password: (\S+)/m)[1]
  const engine = process.argv[3] || 'lean'
  assert(['lean','isabelle'].includes(engine))
  const isabelle = engine === 'isabelle'
  const page = await browser.newPage({ httpCredentials: { username, password } })
  page.setDefaultTimeout(120000)
  const start = Date.now()
  await page.goto(url, { waitUntil: 'domcontentloaded' })
  const chat = page.frameLocator('iframe')
  const prompt = chat.getByLabel('Prompt', { exact: true })
  const key = page.locator('#key')
  await Promise.race([key.waitFor(), prompt.waitFor()])
  if (await key.isVisible() && process.env.PF_TRIAL === '1') {
    await page.locator('#trial').click()
    await prompt.waitFor()
  } else if (await key.isVisible()) {
    assert(process.env.PF_CHAT_KEY_FILE, 'Set PF_CHAT_KEY_FILE for personal sign-in')
    await key.fill('sk-or-invalid')
    await page.getByText('Connect', { exact: true }).click()
    await page.getByText('OpenRouter could not verify').waitFor()
    await page.selectOption('#provider', process.env.PF_PROVIDER || 'openrouter')
    if (process.env.PF_MODEL) await page.selectOption('#model', process.env.PF_MODEL)
    await key.fill(readFileSync(process.env.PF_CHAT_KEY_FILE, 'utf8').trim())
    await page.getByText('Connect', { exact: true }).click()
    await prompt.waitFor()
  }
  console.log('Chat ready after', Math.round((Date.now() - start) / 1000), 'seconds')
  const guest = await request.newContext({ baseURL: url })
  try {
    for (const path of ['/', '/session', '/pty', '/upload', '/global/event', '/terminal/ws']) {
      const headers = path.endsWith('/ws') ? {
        Connection: 'Upgrade', Upgrade: 'websocket', 'Sec-WebSocket-Version': '13',
        'Sec-WebSocket-Key': 'dGhlIHNhbXBsZSBub25jZQ=='
      } : {}
      assert.equal((await guest.get(path, { headers })).status(), 401, path)
    }
  } finally {
    await guest.dispose()
  }

  const session = () => page.frames()[1].url().split('/').pop()
  const id = session()
  assert.match(id, /^ses_/)
  const get = path => page.evaluate(async path => {
    const response = await fetch(path)
    if (!response.ok) throw Error('Could not read ' + path)
    return response.json()
  }, path)
  const list = path => get('/file?path=' + encodeURIComponent(path))
  const read = async path => (await get('/file/content?path=' + encodeURIComponent(path))).content
  const before = new Set((await list('uploads')).map(entry => entry.path))
  const files = {
    'Prime.lean': readFileSync('examples/lean/Broken.lean'),
    'Broken.thy': readFileSync('examples/isabelle/Broken.thy')
  }
  await page.setInputFiles('#files', Object.entries(files).map(([name, buffer]) =>
    ({ name, buffer, mimeType: 'text/plain' })))
  await page.getByText('Uploaded Prime.lean, Broken.thy').waitFor()
  const batch = (await read('uploads/.latest')).trim()
  assert.match(batch, /^uploads\/[a-f0-9]{32}$/)
  assert(!before.has(batch) && !before.has(batch + '/'))
  for (const [name, bytes] of Object.entries(files))
    assert.equal(await read(batch + '/' + name), bytes.toString().trimEnd())
  const marker = 'CHECKED' + Date.now()
  const task = isabelle
    ? 'Check my latest Broken.thy using pf-guest. Make Fixed.thy in the same folder, rename the theory to Fixed and replace False with True.'
    : 'Check my latest Prime.lean using pf-guest. On a copy in the same folder change 8 to 7.'
  await prompt.fill(`${task} Check the copy too. Summarize both verdicts. End with the word ${marker} when both checks finish.`)
  await prompt.press('Enter')
  const answer = chat.getByText(new RegExp(marker + '[.!]?$')).last()
  await answer.waitFor({ timeout: 180000 })
  await Promise.all([
    page.waitForEvent('framenavigated', frame => frame.url().includes(id)),
    page.click('#retry')
  ])
  await answer.waitFor()
  assert.equal(session(), id)
  const records = await list(batch + '/.pf/checks')
  const reports = await Promise.all(records.map(async entry => JSON.parse(await read(entry.path))))
  const claims = isabelle ? ['False', 'True'] : ['Nat.Prime 8', 'Nat.Prime 7']
  for (const [claim, outcome] of [[claims[0], 'rejected'], [claims[1], 'accepted']])
    assert(reports.some(r => r.execution === 'remote' && r.outcome === outcome &&
      r.engine === engine && r.source.includes(claim)), 'Missing ' + outcome + ' record')
  console.log('Browser login, uploads, remote verdicts and reconnect passed.')
}

async function main() {
  const login = readFileSync(process.argv[2], 'utf8')
  const browser = await chromium.launch()
  try { await pilot(browser, login) } finally { await browser.close() }
}
main().catch(error => { console.error(error.message); process.exitCode = 1 })
