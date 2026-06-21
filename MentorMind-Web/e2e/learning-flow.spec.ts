import { expect, test } from '@playwright/test'
import { writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'

test('complete learning workflow', async ({ page }) => {
  const topicName = `Kafka E2E ${Date.now()}`
  await page.addInitScript(() => window.localStorage.clear())
  await page.goto('/')

  await expect(page.getByRole('heading', { name: 'MentorMind' })).toBeVisible()
  await page.getByRole('button', { name: 'Send magic link' }).click()
  await expect(page.getByText('learner@example.com')).toBeVisible()

  await page.getByLabel('Topic title').fill(topicName)
  await page.getByRole('button', { name: 'Create' }).click()
  await expect(page.getByRole('button', { name: new RegExp(topicName) })).toBeVisible()

  const cards = page.locator('.workspace-grid > article')
  await cards.nth(0).getByRole('button', { name: 'Generate' }).click()
  await expect(cards.nth(0).getByText('Mental Model')).toBeVisible({ timeout: 15000 })
  await expect(cards.nth(0).locator('.mermaid-frame')).toBeVisible()

  await cards.nth(1).getByRole('button', { name: 'Generate' }).click()
  await expect(cards.nth(1).getByText('Which statement best describes').first()).toBeVisible()

  await cards.nth(2).getByRole('button', { name: 'Generate' }).click()
  await expect(cards.nth(2).getByText('0% recall').first()).toBeVisible()

  await cards.nth(3).getByRole('button', { name: 'Plan' }).click()
  await expect(cards.nth(3).getByText('Day 1')).toBeVisible()

  await page.getByRole('button', { name: 'Ask' }).click()
  await expect(page.getByText('coach-style answer')).toBeVisible()

  await page.getByRole('button', { name: 'Save note' }).click()
  await expect(page.getByText('Kafka partitions distribute topic data').first()).toBeVisible()

  const notePath = join(tmpdir(), 'mentormind-e2e-note.md')
  writeFileSync(notePath, 'Kafka consumer groups coordinate partition ownership.')
  await page.locator('input[type="file"]').setInputFiles(notePath)
  await page.getByRole('button', { name: 'Upload' }).click()
  await expect(page.getByText('processed')).toBeVisible({ timeout: 15000 })

  await page.getByRole('button', { name: 'Summarize memory' }).click()
  await expect(page.getByText('Next Recommendations')).toBeVisible()

  await page.getByRole('button', { name: 'Complete next' }).click()
  await expect(page.getByText('completed')).toBeVisible()
})
