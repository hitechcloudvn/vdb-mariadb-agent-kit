<p align="center"><img src="docs/presentation/images/banner-vi.png" alt="Tài khoản và skill cho agent dùng vDB MariaDB: Tài khoản quyền tối thiểu và bộ skill cho AI coding agent làm việc với vDB MariaDB"></p>

# Tài khoản và skill cho agent dùng vDB MariaDB

[English](README.md) · **Tiếng Việt**

Một công cụ dòng lệnh và bốn skill cho đội ngũ muốn nối Claude Code, Codex, Cursor hoặc VS Code Copilot vào HiTechCloud vDB MariaDB. `vdb-agent-kit` tạo cho mỗi agent một tài khoản bị giới hạn quyền, sau đó kiểm tra xem quyền có bị thay đổi không. Bộ này dùng kèm [MariaDB AI Plugins](https://github.com/mariadb/ai-plugins) chính thức, không fork và không sao chép. Cần Python 3.10 trở lên.

> Dự án độc lập của HiTechCloud. Không phải sản phẩm chính thức của, và không được MariaDB Foundation hay MariaDB plc bảo trợ. MariaDB là nhãn hiệu của MariaDB plc / MariaDB Foundation.

**Showcase**: [tính năng, luồng xử lý, thành phần](docs/presentation/SHOWCASE.vi.md) · **Bài giới thiệu**: [PowerPoint](docs/presentation/vdb-mariadb-agent-kit-vi.pptx), [PDF](docs/presentation/vdb-mariadb-agent-kit-vi.pdf)

<p align="center"><img src="docs/presentation/images/features-vi.png" alt="Bộ này bổ sung gì cho plugin chính thức: Ba vai trò; Phát hiện lệch quyền; Mẫu SQL thuần; Bốn skill cho agent; Không truyền mật khẩu qua tham số; Kiểm tra định dạng skill"></p>

## Cách hoạt động

<p align="center"><img src="docs/presentation/images/flow-vi.png" alt="Chọn vai trò → Đọc lại SQL → Áp dụng qua TLS → Kiểm tra → Khai báo cho agent"></p>

## Bộ công cụ bổ sung gì

* **CLI `vdb-agent-kit`**: sinh và kiểm tra tài khoản MCP quyền tối thiểu
  (`readonly`, `explain`, `migrator`) có `REQUIRE SSL`, `MAX_USER_CONNECTIONS` và giới hạn
  thời gian chạy câu lệnh.
* **Mẫu SQL** trong [`sql/`](sql) cho ai thích dùng SQL thuần.
* **Các skill HiTechCloud cho agent** theo định dạng [Agent Skills](https://agentskills.io):
  chọn cấu hình, kết nối an toàn, trách nhiệm HA/sao lưu, tương thích phiên bản.
* **Hướng dẫn từng bước**: [docs/agents.vi.md](docs/agents.vi.md).

## Bắt đầu nhanh

```sh
pipx install git+https://github.com/hitechcloudvn/vdb-mariadb-agent-kit
export VDB_AGENT_PASSWORD='<mật-khẩu-mới-từ-kho-bí-mật>'
vdb-agent-kit grants --role readonly --db app
```

Kết quả:

```sql
-- vdb-agent-kit: role=readonly db=app
CREATE USER IF NOT EXISTS 'mcp_ro_app'@'%' IDENTIFIED BY '...';
ALTER USER 'mcp_ro_app'@'%' REQUIRE SSL WITH MAX_USER_CONNECTIONS 5 MAX_STATEMENT_TIME 30;
GRANT SELECT, SHOW VIEW ON `app`.* TO 'mcp_ro_app'@'%';
```

Áp dụng và kiểm tra trên dịch vụ vDB của bạn (thông tin kết nối lấy trong cổng khách hàng
https://my.hitechcloud.vn):

```sh
export VDB_ADMIN_HOST='<your-vdb-host>' VDB_ADMIN_USER='<admin-user>' VDB_ADMIN_SSL_CA=vdb-ca.pem
read -rs VDB_ADMIN_PASSWORD && export VDB_ADMIN_PASSWORD
vdb-agent-kit grants --role readonly --db app --apply
vdb-agent-kit validate --role readonly --db app      # trả về mã 1 nếu quyền bị lệch
```

Sau đó cài plugin chính thức và đăng ký kết nối:

```text
/plugin marketplace add mariadb/ai-plugins      # Claude Code
/plugin install dev@mariadb
```

```sh
mariadb-shell -- mcp setup --addConnection='mariadb://mcp_ro_app@<your-vdb-host>:3306' \
  --passwordEnv=VDB_AGENT_PASSWORD --nonInteractive
```

Hướng dẫn đầy đủ cho từng agent: **[docs/agents.vi.md](docs/agents.vi.md)**.

## Tham chiếu CLI

| Lệnh | Mục đích |
|---|---|
| `vdb-agent-kit roles` | liệt kê vai trò |
| `vdb-agent-kit grants --role R --db DB [--apply] [--revoke]` | in / áp dụng / xoá tài khoản |
| `vdb-agent-kit validate --role R --db DB` | so `SHOW GRANTS` + `SHOW CREATE USER` với vai trò |
| `vdb-agent-kit lint-skills [skills]` | kiểm tra frontmatter `SKILL.md` và quy tắc nội bộ |

Tuỳ chọn: `--user`, `--host` (mặc định `%`), `--max-connections`, `--max-statement-time`,
`--no-global` (bỏ `PROCESS`), `--no-require-ssl` (chỉ cho sandbox cục bộ),
`--password-env VAR` (mặc định `VDB_AGENT_PASSWORD`), `--generate-password`.
Mật khẩu không bao giờ nhận qua tham số dòng lệnh. Kết nối quản trị cho
`--apply`/`validate`: `VDB_ADMIN_HOST`, `VDB_ADMIN_PORT`, `VDB_ADMIN_USER`,
`VDB_ADMIN_PASSWORD`, `VDB_ADMIN_SSL_CA` (luôn dùng TLS).

## Skill

| Skill | Dùng cho |
|---|---|
| [vdb-mariadb-sizing](skills/vdb-mariadb-sizing/SKILL.md) | chọn gói + tuỳ chọn theo mô tả tải (không nêu giá; xem [trang sản phẩm](https://hitechcloud.vn/vdb-mariadb/)) |
| [vdb-mariadb-connect](skills/vdb-mariadb-connect/SKILL.md) | TLS, danh sách IP, VPC riêng, read replica, kết nối MCP |
| [vdb-mariadb-ha-backup](skills/vdb-mariadb-ha-backup/SKILL.md) | HA và thời gian lưu bản sao lưu; phân định trách nhiệm HiTechCloud / khách hàng |
| [vdb-mariadb-version-compat](skills/vdb-mariadb-version-compat/SKILL.md) | 11.8 / 11.4 / 10.11 LTS; MariaDB Vector cần 11.8 |

vDB MariaDB cung cấp 11.8 LTS, 11.4 LTS và 10.11 LTS; MariaDB Vector cần 11.8.
Khi phát triển, hãy giữ một container MariaDB 11.8 cục bộ; chuyển sang vDB chỉ cần đổi DSN.

(Nội dung skill viết bằng tiếng Anh để agent dùng chung; agent vẫn trả lời bằng tiếng Việt
nếu bạn hỏi bằng tiếng Việt.)

## Phát triển

[![CI](https://github.com/hitechcloudvn/vdb-mariadb-agent-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/vdb-mariadb-agent-kit/actions/workflows/ci.yml)

```sh
pip install -e '.[dev]'
ruff check . && ruff format --check . && mypy && pytest
# kiểm thử tích hợp (cần Docker): MariaDB có TLS ở cổng 3311
MARIADB_ROOT_PASSWORD=dev-root-pw scripts/start-mariadb-tls.sh 11.4 3311 /tmp/vdb-certs
VDB_ADMIN_HOST=127.0.0.1 VDB_ADMIN_PORT=3311 VDB_ADMIN_USER=root \
VDB_ADMIN_PASSWORD=dev-root-pw VDB_ADMIN_SSL_CA=/tmp/vdb-certs/ca.pem pytest -m integration
```

CI chạy unit test, kiểm tra skill và kiểm thử tích hợp trên MariaDB **10.11**, **11.4** và **11.8**
(các phiên bản của vDB): áp dụng từng vai trò, kiểm tra `SHOW GRANTS`, xác nhận
`readonly`/`explain` bị từ chối khi ghi và đăng nhập không TLS bị từ chối.

## Liên quan

* MariaDB AI Plugins chính thức: https://github.com/mariadb/ai-plugins (GPL-2.0)
* vDB MariaDB: https://hitechcloud.vn/vdb-mariadb/
* Module Terraform: https://github.com/hitechcloudvn/vdb-mariadb-terraform

## Giấy phép

Apache-2.0, xem [LICENSE](LICENSE).

## Tài liệu dự án

[Giấy phép](LICENSE) · [Thông báo pháp lý](NOTICE) · [Chính sách bảo mật](SECURITY.md) · [Đóng góp](CONTRIBUTING.md) · [Quy tắc ứng xử](CODE_OF_CONDUCT.md) · [Hỗ trợ](SUPPORT.md) · [Nhật ký thay đổi](CHANGELOG.md)
