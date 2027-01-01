const assert = require('node:assert/strict')
const { request } = require('playwright')

async function openWorkspace(browser, login, { protectedPaths = [], ...options } = {}) {
  const baseURL = login.match(/^(?:URL|ProofFriends chat): (https:\/\/\S+)/m)[1]
  const username = login.match(/^Username: (\S+)/m)[1]
  const password = login.match(/^Password: (\S+)/m)[1]
  if (protectedPaths.length) {
    const anonymous = await request.newContext({ baseURL })
    try {
      for (const path of protectedPaths)
        assert.equal((await anonymous.get(path)).status(), 401, path)
    } finally { await anonymous.dispose() }
  }
  const page = await browser.newPage({ baseURL, httpCredentials: { username, password }, ...options })
  page.setDefaultTimeout(90000)
  await page.goto('/', { waitUntil: 'domcontentloaded' })
  if (await page.locator('#welcome').isVisible()) {
    const begin = page.locator('#begin')
    if (options.hasTouch) await begin.tap()
    else await begin.click()
  }
  return page
}

const notebookPaths = ['/notebook.html', '/pf-livebook', '/livebook/']
module.exports = { openWorkspace, notebookPaths }
