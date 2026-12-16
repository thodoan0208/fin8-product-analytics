# Hướng dẫn FIN 8 Product Analytics — Tracy Doan

## Bước 1 — Giữ nguyên MSc
Không sửa, xóa, rename hay upload đè repository Financial-Literacy-Application. FIN 8 năm 2022 là dự án nhóm học thuật; FIN 8 Product Analytics là bài thực hành độc lập sử dụng dữ liệu giả lập, không phải ứng dụng đã triển khai.

## Bước 2 — Cập nhật GitHub repository
Repository hiện tại: https://github.com/thodoan0208/fin8-product-analytics. Cấu trúc đã được khôi phục; không cần tạo repo mới hay upload lại toàn bộ. Nhánh `backup-before-cleanup-20261216` giữ nguyên trạng thái trước khi dọn.
1. Khi cập nhật file, mở đúng thư mục (notebooks, data, reports, assets, src...) rồi chọn Add file > Upload files.
2. Giữ README.md ở root và không upload nguyên ZIP hoặc dồn file vào root.
3. Nếu cập nhật nhiều thư mục, clone repo về máy, sao chép file đúng đường dẫn, kiểm tra `git status`, rồi commit và push. Không force push.
4. Không thay đổi repo MSc Financial-Literacy-Application.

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
