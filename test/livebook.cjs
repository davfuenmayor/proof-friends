// Run on a disposable guest. This shuts down all that guest's Livebook sessions.
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { chromium, request } = require('playwright')

async function main() {
  const login = readFileSync(process.argv[2], 'utf8')
  const url = login.match(/^ProofFriends chat: (https:\/\/\S+)/m)[1]
  const username = login.match(/^Username: (\S+)/m)[1]
  const password = login.match(/^Password: (\S+)/m)[1]
  const anonymous = await request.newContext({ baseURL: url })
  try {
    for (const path of ['/notebook.html', '/pf-livebook', '/livebook/'])
      assert.equal((await anonymous.get(path)).status(), 401, path)
  } finally { await anonymous.dispose() }

  const browser = await chromium.launch()
  try {
    const page = await browser.newPage({ baseURL: url, httpCredentials: { username, password } })
    const state = async () => (await page.request.get('/pf-livebook')).json()
    await page.goto('/', { waitUntil: 'domcontentloaded' })
    if (await page.isVisible('#welcome')) await page.click('#begin')
    const name = 'Test ' + Date.now() + '.livemd'
    await page.getByRole('button', { name: 'Files', exact: true }).click()
    await page.setInputFiles('#files', {
      name, mimeType: 'text/plain', buffer: Buffer.from('# Test\n\n## Calculate\n\n```elixir\n6 * 7\n```\n')
    })
    await page.locator('#result').getByText('Imported Test').waitFor()
    await page.locator('#file-panel').waitFor({ state: 'hidden' })
    await page.getByRole('button', { name: 'Files', exact: true }).click()
    const file = page.locator('#files-list li').filter({ hasText: name })
    assert.equal(await state(), 'stopped', 'Livebook should start on demand')
    const start = Date.now()
    const [book] = await Promise.all([page.waitForEvent('popup'), file.getByText('Open in Livebook').click()])
    await book.locator('.phx-connected').waitFor()
    console.log('Notebook connected in', Date.now() - start, 'ms')
    await book.getByText('Evaluate', { exact: true }).first().click()
    await book.locator('[data-el-output]').getByText('42', { exact: true }).filter({ visible: true }).first().waitFor()
    console.log('Cell returned 42')
    await book.close()
    const [home] = await Promise.all([page.waitForEvent('popup'), page.click('#livebook-link')])
    await home.locator('.phx-connected').waitFor()
    await home.locator('[aria-label="shutdown"]').click()
    await home.getByRole('button', { name: 'Shut Down', exact: true }).click()
    for (let i = 0; i < 20 && await state() !== 'stopped'; i++) await page.waitForTimeout(500)
    assert.equal(await state(), 'stopped')
    for (const path of ['/editor/', '/api/location']) assert.equal((await page.request.get(path)).status(), 200)
    console.log('Livebook stopped, editor and chat available')
  } finally { await browser.close() }
}
main().catch(error => { console.error(error); process.exitCode = 1 })
