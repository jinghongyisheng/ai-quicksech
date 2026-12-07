## 变更说明

<!-- 这个 PR 做了什么?为什么? -->

## 关联 Issue

<!-- closes #123 / relates to # -->

## 变更类型

- [ ] feat(新功能)
- [ ] fix(修复)
- [ ] docs(文档)
- [ ] security(安全)
- [ ] refactor / chore

## 检查清单

- [ ] **遵守合规红线**:未引入任何"绕过访问控制 / 穿透反 AI 机制"的功能
- [ ] **隐私**:数据最小化与 opt-in/可关/可卸载 未被破坏
- [ ] **自测通过**:`cd v2 && python3 demo.py`;`node --check v2/extension/*.js`;scanner 单站扫描
- [ ] **未提交私钥/身份文件**(`owner_key.json` / `node_identity.json` / `*.pem` / `*.key`)
- [ ] 跨端签名一致性未破坏(JS `sortedStringify` ↔ Python `canonical`)
- [ ] 文档 / CHANGELOG 已更新(如需)