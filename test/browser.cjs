// Exercise a guest browser with its configured model. This sends one model request.
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { chromium } = require('playwright')
const { openWorkspace, notebookPaths } = require('./login.cjs')

async function main() {
  const login = readFileSync(process.argv[2], 'utf8')
  const browser = await chromium.launch()
  try {
    const page = await openWorkspace(browser, login, { protectedPaths: [
      '/', '/workspace.css', '/workspace.js', '/api/location', '/chat/', '/upload', '/files',
      '/workspace.zip', '/refresh-shared', '/share', '/space-info', '/download/uploads/sample', '/view/uploads/sample.pdf',
      '/published/shared/sample', '/terminal/', '/editor/', ...notebookPaths
    ] })
    const [editor] = await Promise.all([page.waitForEvent('popup'), page.getByRole('link', { name: /Editor/ }).click()])
    await editor.locator('.monaco-workbench').waitFor()
    await editor.close()
    const chat = page.frameLocator('iframe')
    await chat.getByRole('button', { name: /Choose model/ }).first().waitFor()
    await page.getByRole('button', { name: 'Space', exact: true }).click()
    await page.locator('#space-members').getByText(/Host:/).waitFor()
    await page.locator('#space-panel').getByRole('heading', { name: 'Shared files' }).waitFor()
    const marker = 'PFUPLOAD' + Date.now()
    console.log('Signed in; importing a file…')
    await page.getByRole('button', { name: 'Files', exact: true }).click()
    await page.getByRole('button', { name: 'Import files', exact: true }).waitFor()
    await page.setInputFiles('#files', {
      name: 'pf-browser-test.txt', mimeType: 'text/plain', buffer: Buffer.from(marker)
    })
    await page.locator('#recent-files').getByText('Imported 1 file').waitFor()
    const link = page.locator('#files-list a').filter({ hasText: /pf-browser-test.*\.txt/ }).first()
    await link.waitFor()
    const editorUrl = new URL(await link.getAttribute('href'), page.url())
    assert.equal(editorUrl.pathname, '/editor/')
    const [[action, uri]] = JSON.parse(editorUrl.searchParams.get('payload'))
    assert.equal(action, 'openFile')
    assert.equal(decodeURIComponent(new URL(uri).pathname), '/workspace/projects/uploads/' + await link.textContent())
    await page.getByRole('button', { name: 'Files', exact: true }).click()
    console.log('Import complete; checking the model response…')
    // V2 renders its editor on a canvas, with a small textarea for keyboard input.
    const frame = page.frames()[1]
    const box = await frame.locator('textarea').first().boundingBox()
    assert(box, 'OpenCode input unavailable')
    await page.mouse.click(box.x + 10, box.y + 5)
    await page.keyboard.insertText('Read ~/.config/proof-friends/latest-import.json, then read the latest listed test file and reply with exactly its contents.')
    let created
    page.on('response', response => {
      if (new URL(response.url()).pathname === '/chat/api/session' && response.request().method() === 'POST')
        created = response
    })
    await page.keyboard.press('Enter')
    await frame.getByText(marker, { exact: true }).last().waitFor({ timeout: 180000 })
    if (created) {
      assert.equal(created.request().postDataJSON().location.directory, '/workspace/projects')
      assert.equal(created.status(), 200, 'OpenCode could not start a session')
    }
    await page.reload({ waitUntil: 'domcontentloaded' })
    await chat.getByRole('button', { name: /Choose model/ }).first().waitFor()
    await page.frames()[1].getByText(marker, { exact: true }).last().waitFor()
    console.log('Browser login, upload, model reply and conversation after reload passed.')
  } finally { await browser.close() }
}

main().catch(error => { console.error(error.message); process.exitCode = 1 })
