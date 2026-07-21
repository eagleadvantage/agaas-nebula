# Security Considerations

1. **Approval Tracking:** All approvals logged to audit trail with:
   - User ID who approved
   - File path and line number
   - Before/after checksums
   - Timestamp

2. **File Access:** Workflow respects file permissions:
   - SSH key authentication for remote files
   - Local file access requires runner permissions
   - No read-only bypass of approval

3. **Slack Message Security:**
   - Private channels for sensitive changes
   - Message ephemeral timeout (default 24h)
   - Button responses routed to approval handler only

4. **Conflict Prevention:**
   - Re-verify file state before applying
   - Checksum validation of before-text
   - Atomic file writes (flock + temp + rename)

---
