// Exercise a disposable host and an existing invitation without sending a model request.
const { chromium } = require('playwright')
const { readFileSync } = require('node:fs')
const assert = require('node:assert/strict')

async function open(browser, login) {
  const url = login.match(/^(?:URL|ProofFriends chat): (https:\/\/\S+)/m)[1]
  const username = login.match(/^Username: (\S+)/m)[1]
  const password = login.match(/^Password: (\S+)/m)[1]
  const page = await browser.newPage({
    httpCredentials: { username, password },
    viewport: { width: 375, height: 720 }, hasTouch: true, isMobile: true
  })
  page.setDefaultTimeout(90000)
  await page.goto(url, { waitUntil: 'domcontentloaded' })
  if (await page.locator('#welcome').isVisible()) await page.locator('#begin').tap()
  const app = page.frameLocator('iframe').getByRole('button', { name: /Choose model/ }).first()
  await app.waitFor()
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  assert(await page.locator('.brand img').evaluate(image => image.complete && image.naturalWidth > 0))
  await page.reload({ waitUntil: 'domcontentloaded' })
  await app.waitFor()
  return page
}

async function main() {
  const browser = await chromium.launch()
  try {
    const host = await open(browser, readFileSync(process.argv[2], 'utf8'))
    await host.locator('#help').tap()
    const backup = host.locator('#guide a[download]')
    const [download] = await Promise.all([host.waitForEvent('download'), backup.tap()])
    assert.equal(download.suggestedFilename(), 'host-workspace.zip')
    assert((await download.path()) && !await download.failure())
    await host.locator('#space').tap()
    assert(await host.locator('#guide').isHidden())
    await host.locator('#people').getByText(new RegExp('(^|@)' + process.argv[3] + '[)]?$')).tap()
    await host.locator('#copy').waitFor()
    const invitation = await host.locator('#preview').innerText()
    const link = host.locator('#preview a').first()
    assert.equal(await link.getAttribute('href'), invitation.match(/^ProofFriends chat: (https:\/\/\S+)/m)[1])
    assert.equal(await link.getAttribute('target'), '_blank')
    await host.locator('#people').getByText(new RegExp('(^|@)' + process.argv[3] + '[)]?$')).tap()
    assert.equal(await host.locator('#preview').textContent(), '')
    await host.locator('#people').getByText(new RegExp('(^|@)' + process.argv[3] + '[)]?$')).tap()
    await host.locator('#copy').waitFor()
    assert(invitation.includes('Username: ' + process.argv[3]))
    await host.locator('#secret').tap()
    assert(await host.locator('#copy').isHidden())
    assert.equal(await host.locator('#preview').textContent(), '')
    await host.close()
    const guest = await open(browser, invitation)
    assert(await guest.locator('#space').isHidden())
    assert(await guest.locator('#secret').isHidden())
    await guest.getByRole('button', { name: 'Space', exact: true }).tap()
    await guest.locator('#space-members').getByText(/Host:/).waitFor()
    await guest.locator('#space-panel').getByRole('heading', { name: 'Shared files' }).waitFor()
    await guest.getByRole('button', { name: 'Files', exact: true }).tap()
    assert(await guest.getByRole('button', { name: 'Import files', exact: true }).isVisible())
    console.log('Mobile host, backup, invitation and guest login passed')
  } finally {
    await browser.close()
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1 })
