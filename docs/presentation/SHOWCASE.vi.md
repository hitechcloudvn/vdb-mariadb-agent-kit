<p align="center"><img src="images/banner-vi.png" alt="Tài khoản và skill cho agent dùng vDB MariaDB"></p>

# Showcase: Tài khoản và skill cho agent dùng vDB MariaDB

[English](SHOWCASE.md) · **Tiếng Việt** · [Về README](../../README.vi.md)

Tài khoản quyền tối thiểu và bộ skill cho AI coding agent làm việc với vDB MariaDB.

Tải về: [PowerPoint](vdb-mariadb-agent-kit-vi.pptx) · [PDF](vdb-mariadb-agent-kit-vi.pdf)

## Đừng đưa mật khẩu admin cho agent

| Trước đây | Với dự án này |
| --- | --- |
| Agent đăng nhập bằng tài khoản ứng dụng hoặc admin | Mỗi agent có tài khoản riêng, chỉ dùng được trong một schema |
| Có người cấp thêm quyền mà không ai biết | validate đối chiếu quyền thật với vai trò, lệch thì trả mã thoát 1 |
| Một truy vấn nặng của agent có thể chiếm máy chủ | Vai trò nào cũng giới hạn kết nối; vai trò đọc giới hạn cả thời gian chạy |
| Agent tự đoán cấu hình gói và tính năng từng phiên bản | Skill mô tả cách chọn gói vDB, TLS, HA, sao lưu và khác biệt phiên bản |

## Bộ này bổ sung gì cho plugin chính thức

<img src="images/features-vi.png" alt="Ba vai trò; Phát hiện lệch quyền; Mẫu SQL thuần; Bốn skill cho agent; Không truyền mật khẩu qua tham số; Kiểm tra định dạng skill">

## Từ tài khoản admin đến kết nối MCP an toàn

<img src="images/flow-vi.png" alt="Chọn vai trò → Đọc lại SQL → Áp dụng qua TLS → Kiểm tra → Khai báo cho agent">

## Trong kho mã có gì

| Thành phần | Nhiệm vụ |
| --- | --- |
| src/vdb_agent_kit | CLI, định nghĩa vai trò, sinh SQL, kiểm tra quyền và skill |
| sql/ | Mẫu tài khoản cho ba vai trò bằng SQL thuần |
| skills/ | Bốn skill theo định dạng Agent Skills |
| docs/agents.vi.md | Hướng dẫn từng bước cho Claude Code, Codex, Cursor và VS Code |
| scripts/start-mariadb-tls.sh | Máy chủ TLS cục bộ cho integration test |

## Tạo tài khoản đầu tiên cho agent

1. Cài bằng pipx rồi đặt biến VDB_AGENT_PASSWORD
2. Chạy grants, đọc SQL, rồi chạy lại kèm --apply
3. Chạy validate, sau đó khai báo tài khoản trong plugin chính thức

```bash
pipx install \
  git+https://github.com/hitechcloudvn/vdb-mariadb-agent-kit
export VDB_AGENT_PASSWORD='<new-password>'

# print the SQL, review it
vdb-agent-kit grants --role readonly --db app
# create the account, then check it for drift
vdb-agent-kit grants --role readonly --db app --apply
vdb-agent-kit validate --role readonly --db app
```

## Giới hạn và yêu cầu

- **Plugin chính thức cài riêng.** Máy chủ MCP là mariadb-shell của MariaDB AI Plugins. Bộ này chỉ chuẩn bị tài khoản và skill
- **Có thể không cấp được PROCESS.** Nếu tài khoản admin không có quyền này, thêm --no-global cho vai trò explain
- **migrator sửa được dữ liệu.** Vai trò này có DDL và DML trong một schema. Hãy thử migration trên bản staging trước

## Xem trước bài giới thiệu

[<img src="images/deck-vi.png" alt="Xem trước bài giới thiệu">](vdb-mariadb-agent-kit-vi.pdf)
