# Integration with opensrc

Before recommending a tool, inspect its actual source to understand implementation depth and code quality.

### Pattern: Source Inspection Before Integration

```bash
# Fetch the source code for the tool at the pinned version
toolpath=$(opensrc path npm:some-tool@1.2.3)

# Search for red flags in the implementation
rg "eval|exec|child_process|require\(" $toolpath/src --type js | head -20

# Check the main entry point
cat $toolpath/package.json | jq '.main, .bin'
ls -la $toolpath/lib/ | head -10
```

### Pattern: Multi-Package Comparison

When evaluating alternatives (e.g., "lodash vs underscore"), compare their dependency trees side-by-side:

```bash
# Fetch both versions
path1=$(opensrc path npm:lodash@4.17.21)
path2=$(opensrc path npm:underscore@1.13.6)

# Compare dependency trees
echo "=== Lodash ===" && npm ls --json --prefix $path1 2>/dev/null | jq '.dependencies | keys' | wc -l
echo "=== Underscore ===" && npm ls --json --prefix $path2 2>/dev/null | jq '.dependencies | keys' | wc -l

# Compare file sizes (proxy for complexity)
du -sh $path1 && du -sh $path2
```

**Output:** Quantified comparison for the EPIC decision.
