#!/usr/bin/env node
'use strict'

const fs = require('fs')
const path = require('path')

const [, , variablesDir, configPath, outputPath] = process.argv
if (!variablesDir || !configPath || !outputPath) {
  console.error('Usage: node generate_variable_categories.js <variables_dir> <module_categories.json> <output.json>')
  process.exit(2)
}

const config = JSON.parse(fs.readFileSync(configPath, 'utf8'))
const modules = config.modules || {}
const overrides = config.overrides || {}
const classPattern = /^class\s+([a-z0-9_]+)\s*\(\s*Variable\s*\)\s*:/gm

const result = {}
for (const entry of fs.readdirSync(variablesDir).sort()) {
  if (!entry.endsWith('.py') || entry === '__init__.py') continue
  const stem = entry.slice(0, -3)
  const moduleCategory = modules[stem]
  if (!moduleCategory) {
    throw new Error(`Module '${stem}' is missing from ${configPath}`)
  }
  const source = fs.readFileSync(path.join(variablesDir, entry), 'utf8')
  let match
  while ((match = classPattern.exec(source)) !== null) {
    const varName = match[1]
    result[varName] = overrides[varName] || moduleCategory
  }
}

const sorted = Object.fromEntries(
  Object.keys(result)
    .sort()
    .map(key => [key, result[key]])
)

fs.mkdirSync(path.dirname(outputPath), {recursive: true})
fs.writeFileSync(outputPath, `${JSON.stringify(sorted, null, 2)}\n`, 'utf8')
console.log(`Generated ${Object.keys(sorted).length} variable categories at ${outputPath}`)
