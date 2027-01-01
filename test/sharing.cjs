// Use a disposable space. This publishes a test PDF to its shared files.
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { chromium } = require('playwright')
const { openWorkspace } = require('./login.cjs')

async function main() {
  const browser = await chromium.launch()
  try {
    const [host, sender, recipient] = await Promise.all(process.argv.slice(2, 5).map(file =>
      openWorkspace(browser, readFileSync(file, 'utf8'))))
    const name = `pf-sharing-${Date.now()}.pdf`
    const content = Buffer.from('%PDF-1.4\nProofFriends sharing test\n%%EOF\n')
    await sender.getByRole('button', { name: 'Files', exact: true }).click()
    await sender.setInputFiles('#files', { name, mimeType: 'application/pdf', buffer: content })
    const uploaded = sender.locator('#files-list li').filter({ hasText: name })
    await uploaded.getByRole('button', { name: 'Share', exact: true }).click()
    await sender.getByRole('button', { name: 'Share with space' }).click()
    await uploaded.getByText('View shared copy').waitFor({ timeout: 60000 })
    assert.match(await uploaded.getByText('View shared copy').getAttribute('href'), /^\/view\//)
    for (const [page, refresh] of [[host, false], [recipient, true]]) {
      await page.getByRole('button', { name: 'Space', exact: true }).click()
      if (refresh) await page.locator('#refresh').click()
      const shared = page.locator('#shared-files-list li').filter({ hasText: name })
      const link = shared.getByText(name, { exact: true })
      await link.waitFor({ timeout: 60000 })
      const response = await page.request.get(await link.getAttribute('href'))
      assert.equal(response.status(), 200)
      assert.equal(response.headers()['content-type'], 'application/pdf')
      assert.match(response.headers()['content-disposition'], /^inline;/)
      assert.deepEqual(await response.body(), content)
    }
    console.log('Both guests and the host can share and view the PDF.')
  } finally { await browser.close() }
}

main().catch(error => { console.error(error.message); process.exitCode = 1 })
