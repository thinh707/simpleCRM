# SimpleCRM - Hệ thống quản lý khách hàng

SimpleCRM là một hệ thống quản lý khách hàng nội bộ đơn giản, được xây dựng với Python FastAPI backend và Supabase database.

## Tính năng chính

### Hệ thống người dùng
- Đăng nhập đơn giản với username/password
- Phân quyền hai cấp: Manager và Sale
- Quản lý thông tin cá nhân

### Quản lý khách hàng
- Thông tin khách hàng đầy đủ với các trường bắt buộc
- 17 nhóm ngành được định sẵn
- Kiểm tra trùng lặp mã số thuế với cảnh báo
- CRUD operations với phân quyền
- Chức năng tìm kiếm và lọc nâng cao

### Chuyển giao khách hàng (Manager only)
- Chuyển khách hàng giữa các sale
- Lịch sử chuyển giao chi tiết
- Thông báo tự động khi chuyển giao

### Theo dõi hoạt động chăm sóc
- Ghi nhận các loại hoạt động: gọi điện, email, meeting, demo, follow-up
- Timeline hoạt động theo thời gian
- Reminder và follow-up

### Dashboard và báo cáo
- Dashboard riêng cho Manager và Sale
- Thống kê theo thời gian, ngành, sale
- Export Excel/CSV

## Cài đặt

### Yêu cầu hệ thống
- Python 3.8+
- Supabase account

### Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### Cấu hình database
1. Tạo project mới trên Supabase
2. Copy file `.env.example` thành `.env`
3. Cập nhật thông tin Supabase trong file `.env`:
```
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
SECRET_KEY=your_secret_key_for_jwt
DATABASE_URL=your_supabase_database_url
```

### Tạo database schema
Chạy script SQL trong file `backend/database/schema.sql` trên Supabase SQL Editor để tạo tables và dữ liệu mẫu.

### Chạy ứng dụng
```bash
python main.py
```

Ứng dụng sẽ chạy tại: http://127.0.0.1:8000

## Tài khoản demo

### Manager
- Username: `admin`
- Password: `admin123`

### Sale
- Username: `sale1`
- Password: `sale123`
- Username: `sale2`
- Password: `sale123`

## Cấu trúc project

```
crm_v2/
├── backend/
│   ├── app/
│   │   └── main.py          # FastAPI main application
│   ├── database/
│   │   ├── connection.py    # Supabase connection
│   │   └── schema.sql       # Database schema
│   ├── models/              # Pydantic models
│   ├── routes/              # API routes
│   └── utils/               # Utility functions
├── frontend/
│   ├── static/              # CSS, JS files
│   └── templates/           # HTML templates
├── tests/                   # Test files
├── docs/                    # Documentation
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## API Documentation

Khi ứng dụng đang chạy, truy cập Swagger UI tại:
http://127.0.0.1:8000/docs

## Tính năng chính

### Quản lý khách hàng
- **GET** `/api/customers` - Lấy danh sách khách hàng
- **POST** `/api/customers` - Tạo khách hàng mới
- **PUT** `/api/customers/{id}` - Cập nhật khách hàng
- **DELETE** `/api/customers/{id}` - Xóa khách hàng (Manager only)

### Chuyển giao khách hàng
- **POST** `/api/customers/{id}/transfer` - Chuyển giao khách hàng (Manager only)
- **GET** `/api/customers/{id}/transfer-history` - Lịch sử chuyển giao

### Hoạt động chăm sóc
- **GET** `/api/activities` - Lấy danh sách hoạt động
- **POST** `/api/activities` - Tạo hoạt động mới
- **PUT** `/api/activities/{id}` - Cập nhật hoạt động

### Dashboard và báo cáo
- **GET** `/api/dashboard/stats` - Thống kê dashboard
- **GET** `/api/dashboard/customers-by-industry` - Phân bố theo ngành
- **GET** `/api/dashboard/export/customers` - Export danh sách khách hàng

### Xác thực
- **POST** `/api/auth/login` - Đăng nhập
- **GET** `/api/auth/me` - Thông tin user hiện tại
- **PUT** `/api/auth/me` - Cập nhật profile

## 17 Nhóm ngành

1. CONSTRUCTION
2. ELECTRICAL
3. ENGINEERING PLASTICS
4. FILM
5. FOAMING
6. FURNITURE
7. HOUSEWARES
8. PACKAGING
9. PIPE MANUFACTURE
10. PLASTIC INDUSTRIAL
11. SHOES
12. STATIONERY
13. TEXTILES
14. TOYS
15. TRANSPORT
16. OEM
17. OTHER

## Phân quyền

### Manager
- Toàn quyền xem, thêm, sửa, xóa tất cả khách hàng
- Chuyển giao khách hàng giữa các sale
- Xem thống kê toàn hệ thống
- Tạo tài khoản user mới

### Sale
- Chỉ được xem và chỉnh sửa khách hàng được phân công
- Không có quyền xóa hoặc chuyển giao khách hàng
- Xem thống kê cá nhân

## Troubleshooting

### Lỗi kết nối database
- Kiểm tra thông tin Supabase URL và Key trong file `.env`
- Đảm bảo đã chạy script SQL để tạo tables

### Lỗi authentication
- Kiểm tra SECRET_KEY trong file `.env`
- Xóa localStorage và đăng nhập lại

### Lỗi permission
- Kiểm tra role của user trong database
- Đảm bảo user có quyền truy cập tính năng đó

## Contributing

1. Fork the project
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

This project is licensed under the MIT License.