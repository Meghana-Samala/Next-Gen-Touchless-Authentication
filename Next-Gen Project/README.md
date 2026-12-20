# Next-Gen Touchless Authentication with TOTP and QR Codes

## Project Overview
This project implements a passwordless authentication system using QR codes and Time-Based One-Time Passwords (TOTP).

It provides a secure and convenient authentication method without requiring users to remember traditional passwords.

## Technologies Used
- Python
- Flask
- SQLite
- PyOTP
- QR Code

## Key Features
- User Registration
- Email Verification
- QR Code Generation
- Time-Based One-Time Password Authentication
- Secure Login System

## How It Works
1. User registers with an email address.
2. Email verification is performed.
3. A QR code is generated for authentication setup.
4. The user scans the QR code using an authenticator app.
5. A six-digit OTP is generated every 30 seconds.
6. The system validates the OTP to authenticate the user.

## Project Purpose
The main goal of this project is to provide a secure and convenient passwordless authentication system using QR codes and TOTP.

## Developed Using
Python and Flask