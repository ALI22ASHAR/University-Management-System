# Credentials and Configuration Guide

This document describes the configuration environment variables and default seed credentials required to run the **University Management System**.

---

## 🔐 Environment Variables (`.env`)

The application uses a `.env` file at the root of the project to manage credentials and application configurations. This file is defined in the workspace's [`.gitignore`](file:///c:/Users/Dell/Desktop/Projects/university-management-system/.gitignore) and must **never** be committed to version control.

For convenience, a [`.env.example`](file:///c:/Users/Dell/Desktop/Projects/university-management-system/.env.example) file is provided as a template.

### Configuration Properties

| Key | Description | Default / Example Value |
|---|---|---|
| `APP_NAME` | The display name of the web application. | `University Management System` |
| `APP_VERSION` | The version of the application. | `1.0.0` |
| `MONGO_URI` | The connection URI for the MongoDB server. | `mongodb://localhost:27017` |
| `DATABASE_NAME` | The MongoDB database name where collections are stored. | `university_db` |
| `JWT_SECRET_KEY` | Secret key used to sign JSON Web Tokens for authentication. | *Generate a secure secret (see below)* |
| `JWT_ALGORITHM` | The algorithm used for JWT token signing. | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration lifespan in minutes. | `60` |

### Generating a Secure `JWT_SECRET_KEY`

In production (or for secure local testing), generate a secure random secret key. You can generate one via Python by running:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the printed hexadecimal string and paste it as the value for `JWT_SECRET_KEY` in your `.env` file.

---

## 👥 Default / Seeded Test Accounts

The local database contains the following seeded test accounts. Use these to log in through the application portals:

### 👨‍🏫 Teacher Accounts
| Teacher ID | Name | Email | Password | Department |
| :--- | :--- | :--- | :--- | :--- |
| **`T001`** | Dr. Ahmed | `ahmed@example.com` | `Ahmed123456` | Computer Science |
| **`T002`** | Dr. Sarah | `sarah@university.edu` | `Teacher123456` | Computer Science |
| **`T003`** | Ali Ashar | `aliasharshafique@edu.pk` | `Teacher123456` | Computer Science |

### 🎓 Student Accounts
| Student ID | Name | Email | Password |
| :--- | :--- | :--- | :--- |
| **`S001`** | Ali Raza | `ali.raza@university.edu` | `Student123456` |
| **`S002`** | Ali Ashar | `ali.ashar@university.edu` | `Student123456` |
| **`S003`** | Shan | `shan@university.edu` | `Student123456` |
| **`S004`** | John Doe | `john@university.edu` | `Student123456` |

### 🔑 Admin Account
| Admin ID | Name | Email | Password |
| :--- | :--- | :--- | :--- |
| **`admin`** | System Admin | `admin@university.edu` | `Admin123456` |

---

## 🚀 Setup & Initialization Instructions

Follow these steps to set up credentials and launch the application:

1. **Create the Environment File**:
   Copy the example template to create your own configuration file:
   ```bash
   cp .env.example .env
   ```

2. **Configure Database & Secrets**:
   Open the `.env` file and edit `MONGO_URI`, `DATABASE_NAME`, and `JWT_SECRET_KEY` as needed. Make sure your MongoDB instance is running.

3. **Seed Default Accounts**:
   Run the database seed script to insert the default accounts:
   ```bash
   python -m app.database.seed
   ```

4. **Start the Application**:
   Run the FastAPI and NiceGUI development server:
   ```bash
   python -m app.main
   ```
