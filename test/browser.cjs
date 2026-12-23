// Exercise a guest browser with its configured model. This sends one model request.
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
    for (const path of ['/', '/api/location', '/chat/', '/upload', '/terminal/'])
      assert.equal((await anonymous.get(path)).status(), 401, path)
  } finally { await anonymous.dispose() }

  const browser = await chromium.launch()
  try {
    const page = await browser.newPage({ httpCredentials: { username, password } })
    page.setDefaultTimeout(90000)
    await page.goto(url, { waitUntil: 'domcontentloaded' })
    const chat = page.frameLocator('iframe')
    await chat.getByRole('button', { name: /Choose model/ }).first().waitFor()
    const marker = 'PFUPLOAD' + Date.now()
    console.log('Signed in; uploading a file…')
    await page.setInputFiles('#files', {
      name: 'pf-browser-test.txt', mimeType: 'text/plain', buffer: Buffer.from(marker)
    })
    await page.locator('#result').getByText('Uploaded pf-browser-test.txt').waitFor()

    console.log('Upload complete; checking the model response…')
    // V2 renders its editor on a canvas, with a small textarea for keyboard input.
    const frame = page.frames()[1]
    const box = await frame.locator('textarea').first().boundingBox()
    assert(box, 'OpenCode input unavailable')
    await page.mouse.click(box.x + 10, box.y + 5)
    await page.keyboard.insertText('Read uploads/.latest, then read pf-browser-test.txt in that folder and reply with exactly its contents.')
    await page.keyboard.press('Enter')
    await frame.getByText(marker, { exact: true }).last().waitFor({ timeout: 180000 })
    await page.click('#more summary')
    await page.click('#pause')
    await page.click('#more summary')
    await page.click('#retry')
    await chat.getByRole('button', { name: /Choose model/ }).first().waitFor()
    await page.frames()[1].getByText(marker, { exact: true }).last().waitFor()
    console.log('Browser login, upload, model reply and reconnect passed.')
  } finally { await browser.close() }
}

main().catch(error => { console.error(error.message); process.exitCode = 1 })
