Hypotheses Draft — LLM for Unit Test Case Generation
Ngày: 2026-06-05
===================================================

RQ1 — Branch Coverage của GPT-4o
--------------------------------
- H0 (Null Hypothesis): Bộ test case sinh bởi GPT-4o zero-shot KHÔNG đạt mức độ bao phủ nhánh trung vị tối thiểu 75% trên các hàm Java và Python có độ phức tạp trung bình.
  - Formal statement: H0: Median(Coverage_GPT4) < 75%
- H1 (Alternative Hypothesis): Bộ test case sinh bởi GPT-4o zero-shot ĐẠT mức độ bao phủ nhánh trung vị tối thiểu 75% trên các hàm Java và Python có độ phức tạp trung bình.
  - Formal statement: H1: Median(Coverage_GPT4) >= 75%
- Statistical test dự kiến: Wilcoxon signed-rank test (one-tailed, right-tailed) (a = 0.05).
  - Lý do: Kiểm định phi tham số so sánh trung vị của một mẫu liên tục (branch coverage %) với một ngưỡng cố định (75%), phù hợp cho mẫu kích thước nhỏ (N = 50) và không có giả định phân phối chuẩn.

RQ2 — So sánh Mutation Score với Công cụ tự động truyền thống Randoop
---------------------------------------------------------------------
- H0 (Null Hypothesis): Trung vị mutation score của bộ test do GPT-4o sinh ra KHÔNG cao hơn bộ test do Randoop sinh ra trên các hàm Java.
  - Formal statement: H0: Median(Mutation_GPT4_Java) <= Median(Mutation_Randoop)
- H1 (Alternative Hypothesis): Trung vị mutation score của bộ test do GPT-4o sinh ra cao hơn bộ test do Randoop sinh ra trên các hàm Java có ý nghĩa thống kê.
  - Formal statement: H1: Median(Mutation_GPT4_Java) > Median(Mutation_Randoop)
- Statistical test dự kiến: Mann-Whitney U test (one-tailed, right-tailed) (a = 0.05).
  - Lý do: So sánh hai nhóm điểm số độc lập (GPT-4o vs Randoop) không giả định phân phối chuẩn.

RQ3 — Ảnh hưởng của Cyclomatic Complexity
-----------------------------------------
- H0 (Null Hypothesis): Độ phức tạp Cyclomatic Complexity (CC) KHÔNG tương quan nghịch với chất lượng test case (branch coverage và mutation score) do GPT-4o sinh ra.
  - Formal statement: H0: rho >= 0
- H1 (Alternative Hypothesis): Độ phức tạp Cyclomatic Complexity (CC) tương quan nghịch có ý nghĩa thống kê với chất lượng test case do GPT-4o sinh ra (CC càng cao thì chất lượng test case càng giảm).
  - Formal statement: H1: rho < 0
- Statistical test dự kiến: Spearman's rank correlation (one-tailed, left-tailed) (a = 0.05).
  - Lý do: Đo lường mối tương quan phi tuyến giữa một biến ordinal/rời rạc (CC) và các biến liên tục (coverage, mutation score) không yêu cầu phân phối chuẩn.
