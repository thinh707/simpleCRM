# Hướng dẫn cài đặt SimpleCRM

## Bước 1: Cài đặt dependencies
```bash
pip install fastapi uvicorn supabase python-multipart jinja2 passlib python-dotenv pydantic httpx
```

## Bước 2: Cấu hình Supabase

1. **Tạo project mới trên Supabase:**
   - Truy cập https://supabase.com
   - Tạo project mới

2. **Lấy thông tin kết nối:**
   - Vào Settings → API
   - Copy `Project URL` và `anon public key`

3. **Cập nhật file .env:**
   ```
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.your_anon_key...
   SECRET_KEY=my-super-secret-jwt-key-change-this-in-production
   ```

## Bước 3: Tạo database schema

1. **Vào SQL Editor trên Supabase Dashboard**
2. **Copy và chạy nội dung từ file `backend/database/schema.sql`:**

```sql
-- SimpleCRM Database Schema

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('manager', 'sale')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Industry groups enum
CREATE TYPE industry_group AS ENUM (
    'CONSTRUCTION',
    'ELECTRICAL',
    'ENGINEERING PLASTICS',
    'FILM',
    'FOAMING',
    'FURNITURE',
    'HOUSEWARES',
    'PACKAGING',
    'PIPE MANUFACTURE',
    'PLASTIC INDUSTRIAL',
    'SHOES',
    'STATIONERY',
    'TEXTILES',
    'TOYS',
    'TRANSPORT',
    'OEM',
    'OTHER'
);

-- Customers table
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    tax_code VARCHAR(50) UNIQUE NOT NULL,
    company_name VARCHAR(200),
    contact_person VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    product VARCHAR(500) NOT NULL,
    registration_date DATE NOT NULL,
    discussion_content TEXT NOT NULL,
    industry_group industry_group NOT NULL,
    notes TEXT,
    assigned_sale_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Customer transfers table
CREATE TABLE customer_transfers (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    from_sale_id INTEGER REFERENCES users(id),
    to_sale_id INTEGER NOT NULL REFERENCES users(id),
    transferred_by INTEGER NOT NULL REFERENCES users(id),
    transfer_reason TEXT,
    transfer_date TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Activity types enum
CREATE TYPE activity_type AS ENUM (
    'phone_call',
    'email',
    'meeting',
    'product_demo',
    'follow_up',
    'other'
);

-- Customer activities table
CREATE TABLE customer_activities (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    activity_type activity_type NOT NULL,
    description TEXT NOT NULL,
    activity_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by INTEGER NOT NULL REFERENCES users(id),
    files_attached TEXT[],
    next_follow_up DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Notifications table
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    notification_type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX idx_customers_tax_code ON customers(tax_code);
CREATE INDEX idx_customers_assigned_sale ON customers(assigned_sale_id);
CREATE INDEX idx_customers_industry ON customers(industry_group);
CREATE INDEX idx_customer_transfers_customer ON customer_transfers(customer_id);
CREATE INDEX idx_customer_activities_customer ON customer_activities(customer_id);
CREATE INDEX idx_customer_activities_date ON customer_activities(activity_date);
CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_unread ON notifications(user_id, is_read);

-- Insert default admin user
INSERT INTO users (username, password, display_name, role)
VALUES ('admin', 'admin123', 'System Administrator', 'manager');

-- Insert sample sales users
INSERT INTO users (username, password, display_name, role)
VALUES
    ('sale1', 'sale123', 'Nguyễn Văn A', 'sale'),
    ('sale2', 'sale123', 'Trần Thị B', 'sale'),
    ('manager1', 'manager123', 'Lê Văn C', 'manager');
```

## Bước 4: Chạy ứng dụng

```bash
python main.py
```

Ứng dụng sẽ chạy tại: http://127.0.0.1:8000

## Tài khoản demo

- **Manager**: admin / admin123
- **Sale**: sale1 / sale123

## Lưu ý

- Export Excel tạm thời bị tắt do lỗi pandas trên Windows
- Chỉ hỗ trợ export JSON và CSV
- Đảm bảo đã điền đúng thông tin Supabase trong file .env

## Troubleshooting

### Lỗi "Invalid URL"
- Kiểm tra SUPABASE_URL trong file .env
- Đảm bảo URL có định dạng: https://your-project-id.supabase.co

### Lỗi kết nối database
- Kiểm tra SUPABASE_KEY trong file .env
- Đảm bảo đã chạy SQL schema trên Supabase

### Trang không tải được
- Kiểm tra tất cả dependencies đã được cài đặt
- Đảm bảo không có lỗi trong console