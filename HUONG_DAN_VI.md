# Hướng dẫn FIN 8 Product Analytics — Tracy Doan

## Bước 1 — Giữ nguyên MSc
Không sửa, xóa, rename hay upload đè repository Financial-Literacy-Application. FIN 8 năm 2022 là dự án nhóm học thuật; FIN 8 Product Analytics là bài thực hành độc lập sử dụng dữ liệu giả lập, không phải ứng dụng đã triển khai.

## Bước 2 — Tạo GitHub repository
1. Giải nén FIN8_Product_Analytics_Portfolio.zip.
2. Tạo repo mới tại https://github.com/new, tên `fin8-product-analytics`. Chọn Public nếu muốn nhà tuyển dụng xem. Không tự tạo thêm README nếu upload README có sẵn.
3. Vào repo > Add file > Upload files (repo trống có thể hiện link uploading an existing file).
4. Mở thư mục fin8_product_analytics, kéo **nội dung bên trong** gồm README.md, requirements.txt và các thư mục vào repo. Không chỉ upload ZIP hoặc bọc thêm thư mục cha. Kiểm tra README.md nằm ở thư mục gốc. Có thể dùng Git CLI nếu giao diện không giữ cấu trúc.
5. Commit: `Add synthetic FIN 8 product analytics portfolio`.
6. Xem README, ảnh preview, các notebook. Chỉ public khi đã rà soát nội dung.

Git CLI tùy chọn (chạy trong thư mục đã giải nén, repo GitHub mới phải tồn tại):
```bash
git init
git add .
git commit -m "Add synthetic FIN 8 product analytics portfolio"
git branch -M main
git remote add origin https://github.com/thodoan0208/fin8-product-analytics.git
git push -u origin main
```

## Bước 3 — Chạy Python trên máy
Mở terminal tại thư mục chứa README.md; khuyến nghị Python 3.12. Thực hiện lệnh ở mục Reproduce của README. Khi regenerate, dữ liệu và báo cáo trong project được tạo lại. Xem reports/test_log.txt để đối chiếu kiểm thử có sẵn; chạy test để kiểm tra máy của bạn.

## Bước 4 — Chạy Google Colab
Tạo notebook mới hoặc mở một notebook có sẵn. Upload ZIP vào /content bằng thanh Files. Chạy cell setup sau ở đầu notebook:
```python
!unzip -o /content/FIN8_Product_Analytics_Portfolio.zip -d /content
%cd /content/fin8_product_analytics
!pip install -r requirements.txt
!python -m src.generate
!python -m src.pipeline
!python -m unittest discover -v
!python -m src.analyze
```
Nếu Colab yêu cầu restart runtime sau cài đặt, restart rồi chạy lại từ %cd. Sau đó mở notebook 01, 02, 03 và chạy từng cell; mỗi notebook cần root project tồn tại trong session tương ứng. Colab environment chưa được chạy trực tiếp khi tạo gói.

## Bước 5 — Đọc dữ liệu và kết quả
- 01: primary/foreign key, schema SQL, reconciliation.
- 02: cohort retention, funnel, channel, course. Tự tính lại tỷ lệ; không đưa user mới chưa đủ thời gian vào mẫu số.
- 03: kiểm định A/B, CI, quiz trước/sau, phân nhóm. Không diễn giải synthetic thành bằng chứng thực tế.
- Mở reports/executive_kpis.csv và assets/dashboard_preview.png để đối chiếu.

## Bước 6 — Power BI Desktop
Import CSV theo powerbi/DASHBOARD_SPEC.md. Tạo quan hệ, nhập từng DAX measure trong powerbi/measures.dax. Tạo 4 trang, đối chiếu KPI, lưu PBIX. Chụp ảnh dashboard sau khi bạn đã chạy thực tế rồi thay ảnh hoặc bổ sung trong assets/. Thiết kế và DAX là hướng dẫn, chưa kiểm thử bằng Power BI Desktop.

## Bước 7 — Cập nhật LinkedIn và portfolio website
LinkedIn > Projects > Add project: 
**FIN 8 — Financial Learning Product Analytics (Independent Portfolio)**
Description: Independent synthetic-data extension inspired by my 2022 MSc financial literacy prototype. Built a reproducible Python and SQLite analytics workflow covering product funnels, cohort retention, simulated onboarding A/B testing, paired quiz analysis and exploratory learner segmentation. Includes data quality checks and a dashboard design specification. No production or real user outcomes are claimed.

Skills: Product Analytics, SQL, Python, Statistical Analysis, Experimentation.
Chỉ gắn URL GitHub repo mới sau khi bạn đã tạo và kiểm tra. Giữ dự án MSc riêng. Trên website thêm project vào nhóm Product Analytics; trạng thái Synthetic analytics prototype. Không ghi dashboard Power BI completed nếu chưa tự xây dựng và đối chiếu.

## Bước 8 — Phỏng vấn và phát triển
- Business problem: nhiều người signup nhưng ít hoàn tất khóa học. 
- Analytics engineering: grain, FK, cohort maturity, SQL marts, quality reconciliation.
- Data science: hypothesis, confidence interval, selection bias, clustering.
- Recommendation: thử onboarding trên người dùng thật với guardrails; cải thiện course completion; xác thực quiz gain trên mẫu đại diện.
- Nói rõ toàn bộ số liệu là giả lập, không phải cải thiện thực tế của doanh nghiệp. 
- Roadmap tiếp theo: instrument event timestamps, định nghĩa tracking plan với Product/Engineering; kiểm định thực nghiệm thực tế, bổ sung CI pipeline, data freshness, semantic layer; ghi lại decision log và ownership. Không cần làm ngay để nộp hồ sơ tháng 12.
