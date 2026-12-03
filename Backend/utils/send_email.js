#!/usr/bin/env node
/**
 * Node.js script to send emails using Nodemailer
 * Called from Python Django backend
 */

const nodemailer = require('nodemailer');
const fs = require('fs');
const path = require('path');

// Get email data file path from command line argument
const emailDataFile = process.argv[2];

if (!emailDataFile) {
    console.error('Error: Email data file path required');
    process.exit(1);
}

// Read email data
let emailData;
try {
    const data = fs.readFileSync(emailDataFile, 'utf8');
    emailData = JSON.parse(data);
} catch (error) {
    console.error('Error reading email data:', error.message);
    process.exit(1);
}

// Email configuration
console.log('Email User:', process.env.EMAIL_USER || 'luffyraj29@gmail.com');
console.log('Email Pass length:', (process.env.EMAIL_PASS || 'your-app-password').length);

const transporter = nodemailer.createTransport({
    host: 'smtp.gmail.com',
    port: 587,
    secure: false, // true for 465, false for other ports
    auth: {
        user: process.env.EMAIL_USER || 'luffyraj29@gmail.com',
        pass: process.env.EMAIL_PASS || 'your-app-password' // Use App Password for Gmail
    }
});

// Send email
async function sendEmail() {
    try {
        const info = await transporter.sendMail({
            from: `"DONAURA Platform" <${process.env.EMAIL_USER || 'luffyraj29@gmail.com'}>`,
            to: emailData.to,
            subject: emailData.subject,
            html: emailData.html
        });

        console.log('Email sent successfully:', info.messageId);
        process.exit(0);
    } catch (error) {
        console.error('Error sending email:', error.message);
        process.exit(1);
    }
}

// Verify transporter configuration
transporter.verify((error, success) => {
    if (error) {
        console.error('SMTP configuration error:', error.message);
        process.exit(1);
    } else {
        console.log('SMTP server is ready to send emails');
        sendEmail();
    }
});