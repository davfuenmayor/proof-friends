// Exercise a disposable guest's Loge Smart Cells. This starts Livebook and downloads notebook dependencies.
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { chromium } = require('playwright')
const { openWorkspace } = require('./login.cjs')

async function main() {
  const browser = await chromium.launch()
  try {
    const page = await openWorkspace(browser, readFileSync(process.argv[2], 'utf8'))
    const assets = [], errors = []
    page.context().on('response', response => {
      if (/\/public\/sessions\/.*\/assets\/.*\/cell\.js/.test(response.url())) assets.push(response)
    })
    await page.getByRole('button', { name: 'Explore', exact: true }).click()
    const example = page.locator('details[data-book="preferences"]')
    await example.locator('summary').click()
    const [book] = await Promise.all([
      page.waitForEvent('popup'), example.getByText('Open in Livebook').click()
    ])
    book.on('console', message => {
      if (message.type() === 'error') errors.push(message.text())
    })
    await book.locator('.phx-connected').waitFor({ timeout: 120000 })
    await book.getByText('Evaluate', { exact: true }).first().click()
    for (let i = 0; i < 180 && !assets.some(response => response.status() === 200); i++)
      await book.waitForTimeout(1000)
    assert(assets.some(response => response.status() === 200), 'Smart Cell JavaScript did not load')
    await book.waitForTimeout(2000)
    assert(!errors.some(message => /CORS|Failed to load the widget JS module/i.test(message)), errors.join('\n'))
    console.log('Loge Smart Cell assets loaded in Livebook.')
  } finally { await browser.close() }
}

main().catch(error => { console.error(error.message); process.exitCode = 1 })
