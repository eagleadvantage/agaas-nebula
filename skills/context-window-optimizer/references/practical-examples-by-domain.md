# Practical Examples by Domain

### contracting Leads (Eagle Advantage Context)

**Goal:** Extract qualified leads from a web directory (1000+ listings).

Without compression:
- Fetch page → 50KB
- Load all 50KB into context
- Manually parse for "roof replacement" + "the-city" matches
- Cost: 10,000 tokens in context

With compression:
```bash
exec curl https://directory.example.com/contracting | \
  grep -i "roof replacement" | \
  grep -i "the-city" | \
  awk -F'|' '{print $1, $2, $3}' | \
  head -50
```
- Cost: 50 lines in context (~800 tokens)
- Savings: 9,200 tokens

---

### Clinical Protocols (SiteOS Context)

**Goal:** Find all drug interaction warnings in a 500KB protocol PDF (text extracted).

Without compression:
- Extract PDF → 500KB text
- Load into context
- Search for "contraindicated" or "warning"
- Cost: 100,000+ tokens

With compression:
```bash
exec python3 << 'EOF'
with open('/tmp/protocol.txt') as f:
    lines = f.readlines()

warnings = [line for line in lines if 'contraindicated' in line.lower()]
for w in warnings[:50]:  # Limit to first 50
    print(w.strip())
EOF
```
- Cost: 50 lines in context (~800 tokens)
- Savings: 99,200+ tokens

---

### Design Portfolios (a-company Context)

**Goal:** Catalog all design project images from a portfolio website.

Without compression:
- Fetch portfolio page → 100KB HTML + metadata
- Parse manually in context for image URLs
- Cost: 20,000 tokens

With compression:
```bash
exec curl https://a-companyinteriors.com/portfolio | \
  grep -o '<img[^>]*src="[^"]*"' | \
  sed 's/.*src="\([^"]*\)".*/\1/' | \
  sort -u
```
- Cost: 30-50 lines (~500 tokens)
- Savings: 19,500 tokens

---
