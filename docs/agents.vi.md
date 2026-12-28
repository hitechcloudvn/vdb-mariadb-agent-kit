# Từng bước: AI coding agent + vDB MariaDB

> [English](agents.md) | **Tiếng Việt**

Hướng dẫn này dùng **MariaDB AI Plugins chính thức** (https://github.com/mariadb/ai-plugins,
trang https://ai-plugins.mariadb.org). Bộ công cụ này không fork hay đóng gói lại plugin:
bạn cài plugin từ marketplace của MariaDB, rồi dùng thêm công cụ tạo tài khoản và các skill
HiTechCloud của repo này. Các lệnh bên dưới lấy theo README upstream tại thời điểm viết —
nếu có khác biệt, hãy theo upstream.

(`github.com/MariaDB/mcp`, MCP server Python cũ, đã ngừng phát triển từ 03/11/2026 —
không dùng cho thiết lập mới.)

## 0. Chuẩn bị

* Một dịch vụ vDB MariaDB đã đặt trong cổng khách hàng https://my.hitechcloud.vn
  (trang sản phẩm: https://hitechcloud.vn/vdb-mariadb/).
* Lấy từ cổng khách hàng: host (`<your-vdb-host>`), cổng, tài khoản quản trị, chứng chỉ CA
  (lưu thành `vdb-ca.pem`).
* IP công khai của máy bạn đã có trong **danh sách IP được phép** của dịch vụ (hoặc dùng
  kết nối VPC riêng từ máy chủ trong HiTechCloud).

## 1. Tạo tài khoản quyền tối thiểu cho agent

Mỗi kết nối MCP dùng một tài khoản riêng, chỉ có đúng quyền cần cho việc của nó.

```sh
pipx install git+https://github.com/hitechcloudvn/vdb-mariadb-agent-kit   # hoặc: pip install <wheel trong Releases>

export VDB_ADMIN_HOST='<your-vdb-host>' VDB_ADMIN_PORT=3306
export VDB_ADMIN_USER='<admin-user>' VDB_ADMIN_SSL_CA="$PWD/vdb-ca.pem"
read -rs VDB_ADMIN_PASSWORD && export VDB_ADMIN_PASSWORD
read -rs VDB_AGENT_PASSWORD && export VDB_AGENT_PASSWORD   # mật khẩu mới cho tài khoản agent

vdb-agent-kit grants --role readonly --db app            # xem SQL trước
vdb-agent-kit grants --role readonly --db app --apply    # tạo tài khoản
vdb-agent-kit validate --role readonly --db app          # kiểm tra: dòng OK / FAIL
```

| Vai trò | Quyền | Dùng cho |
|---|---|---|
| `readonly` | `SELECT`, `SHOW VIEW` trên một schema, giới hạn câu lệnh 30 giây | tìm hiểu schema và dữ liệu, trả lời câu hỏi |
| `explain` | readonly + `PROCESS` toàn cục, giới hạn 60 giây | tối ưu truy vấn, `SHOW EXPLAIN FOR <id>` |
| `migrator` | DDL + DML trong một schema, tối đa 2 kết nối | chạy migration đã được duyệt (ưu tiên bản staging) |

Mọi tài khoản đều có `REQUIRE SSL` và `MAX_USER_CONNECTIONS`. Nếu tài khoản quản trị
không cấp được `PROCESS`, thêm `--no-global`. Bản SQL thuần nằm trong [`sql/`](../sql).

## 2. Cài plugin chính thức vào agent

### Claude Code

```text
/plugin marketplace add mariadb/ai-plugins
/plugin install dev@mariadb
```

### Codex

```sh
codex plugin marketplace add mariadb/ai-plugins
codex plugin add dev@mariadb
```

### Cursor

**Customize → + Add Marketplace**, dán `https://github.com/mariadb/ai-plugins`, rồi
**Add** plugin `dev`.

### VS Code (GitHub Copilot)

```sh
code --install-extension MariaDB.mariadb-shell
```

Extension cung cấp MCP server `mariadb-shell` với tên **MariaDB** trong danh sách MCP
server của VS Code. Màn hình **Connections** của extension có thể thay cho bước 3: thêm
kết nối vDB ở đó và tích **Allow MCP access to this connection**.

Lần đầu agent khởi động MCP server, plugin sẽ tải `mariadb-shell` (đặt ở
`~/.local/bin/mariadb-shell` nếu `PATH` chưa có).

## 3. Cho phép kết nối vDB (một lần trên mỗi máy)

Ban đầu MCP server không được phép kết nối tới đâu cả. Thêm kết nối vDB bằng tài khoản
agent — mật khẩu đọc từ biến môi trường và lưu trong kho bí mật của shell, không bao giờ
nằm trên dòng lệnh:

```sh
mariadb-shell -- mcp setup \
  --addConnection='mariadb://mcp_ro_app@<your-vdb-host>:3306' \
  --passwordEnv=VDB_AGENT_PASSWORD --nonInteractive
mariadb-shell -- mcp setup --show
```

URI `mariadb://` bắt buộc TLS và xác minh chứng chỉ máy chủ. Hãy đảm bảo CA lấy từ cổng
khách hàng được tin cậy (kho chứng chỉ hệ thống, hoặc tuỳ chọn CA của kết nối theo tài
liệu mariadb-shell). Cách tương tác: `mariadb-shell -- mcp setup`.

## 4. Thêm các skill HiTechCloud

Các skill trong [`skills/`](../skills) theo định dạng Agent Skills
(`skills/<tên>/SKILL.md`). Sao chép chúng cạnh các skill chính thức:

```sh
git clone https://github.com/hitechcloudvn/vdb-mariadb-agent-kit
# Claude Code (skill cá nhân)
mkdir -p ~/.claude/skills && cp -r vdb-mariadb-agent-kit/skills/* ~/.claude/skills/
# Codex
mkdir -p ~/.codex/skills && cp -r vdb-mariadb-agent-kit/skills/* ~/.codex/skills/
# Trong dự án (agent đọc .agents/skills hoặc .claude/skills)
mkdir -p .claude/skills && cp -r vdb-mariadb-agent-kit/skills/* .claude/skills/
```

| Skill | Chức năng |
|---|---|
| `vdb-mariadb-sizing` | chọn gói + tuỳ chọn đặt hàng theo mô tả tải (không nêu giá) |
| `vdb-mariadb-connect` | TLS, danh sách IP, VPC, read replica, kết nối MCP |
| `vdb-mariadb-ha-backup` | tuỳ chọn HA và sao lưu; phần HiTechCloud quản lý và phần khách hàng tự lo |
| `vdb-mariadb-version-compat` | 10.11 so với 11.4; MariaDB Vector cần 11.8 (vDB chưa có) |

## 5. Thử ngay

> *Bảng nào trong `app` chưa có khoá chính?*
> *Giải thích vì sao truy vấn này chậm và đề xuất index.*
> *Chọn gói vDB MariaDB cho 40 GB dữ liệu, 300 truy vấn/giây, 90 % là đọc.*

## Lưu ý bảo mật

* Mỗi agent, mỗi việc một tài khoản; đổi mật khẩu định kỳ; `DROP USER` khi xong
  (`vdb-agent-kit grants --role readonly --db app --revoke`).
* Dùng `readonly` để khám phá. Chỉ dùng `migrator` trên bản staging hoặc khi có người duyệt.
* Cơ chế guard của plugin chính thức giữ agent dùng công cụ MCP thay vì chạy `mariadb`
  với mật khẩu trên dòng lệnh — hãy giữ nó bật.
