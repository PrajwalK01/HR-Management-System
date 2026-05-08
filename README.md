# HR Management System (HRMS) - v26.2.0.0

A professional, full-stack Human Resource Management System built with **Python/Flask**, **Firebase Firestore**, and a premium **Glassmorphism UI**.

![HRMS Block Diagram](hrms_block_diagram.png)

## 🌟 Key Features

- **Premium UI/UX**: Custom "Glassmorphism" design system using Vanilla CSS.
- **Role-Based Access Control (RBAC)**: Distinct dashboards for HR Administrators and Employees.
- **Automated Payroll**: Monthly salary processing with "Paid/Pending" status tracking and digital payment simulation.
- **Notification Engine**: Real-time alerts for salary credits, expense approvals, and leave statuses.
- **Expense & Leave Management**: Streamlined submission and approval workflows with professional reference IDs (`LV-XXXXXX`, `EXP-XXXXXX`).
- **Performance Optimized**: Parallelized database authentication using Python `ThreadPoolExecutor` for sub-second login response times.

## 🚀 Tech Stack

- **Backend**: Python 3.10+, Flask
- **Database**: Google Firebase Firestore (NoSQL)
- **Frontend**: HTML5, Vanilla CSS3 (Custom Design System), JavaScript (ES6+)
- **Security**: Bcrypt Hashing, Server-Side Sessions

## 📂 Project Structure

```text
HR_Management_Fixed/
├── app.py              # Main Flask Application
├── db.py               # Firebase Initialization
├── routes/             # Modular API Routes (Auth, Payroll, Leaves, etc.)
├── static/             # CSS (Glassmorphism), Images, and JS
├── templates/          # HTML Templates
└── HRMS_Report.tex     # Comprehensive Project Report (LaTeX)
```

## 🛠️ Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/HR_Management_Fixed.git
   cd HR_Management_Fixed
   ```

2. **Install dependencies**:
   ```bash
   pip install -r HR_Management_Fixed/requirements.txt
   ```

3. **Configure Firebase**:
   - Place your `firebase_key.json` in the `HR_Management_Fixed/` directory.
   - Update `db.py` if necessary.

4. **Run the application**:
   ```bash
   python HR_Management_Fixed/app.py
   ```

## 📄 Project Report
A detailed technical report is available in the root directory: `HRMS_Report.tex`. This includes the database schema, architecture diagrams, and testing results.

## 🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

---
*Developed for DBMS Project Evaluation.*
