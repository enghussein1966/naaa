#!/usr/bin/env python3
"""
Advanced Media Web Interface
واجهة ويب متقدمة لنظام تدريب الوسائط
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from flask_cors import CORS
import os
import json
from pathlib import Path
from advanced_media_training_system import get_media_system

app = Flask(__name__)
CORS(app)

# HTML Template for the media interface
MEDIA_INTERFACE_HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>نظام تدريب الوسائط المتقدم - Advanced Media Training System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            direction: rtl;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 1.2rem;
            opacity: 0.9;
        }
        
        .tabs {
            display: flex;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .tab {
            flex: 1;
            padding: 15px 20px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            border: none;
            background: white;
            color: #333;
            font-size: 1rem;
        }
        
        .tab.active {
            background: #667eea;
            color: white;
        }
        
        .tab:hover {
            background: #f0f0f0;
        }
        
        .tab.active:hover {
            background: #5a6fd8;
        }
        
        .content {
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            min-height: 500px;
        }
        
        .section {
            display: none;
        }
        
        .section.active {
            display: block;
        }
        
        .upload-area {
            border: 3px dashed #ddd;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            margin-bottom: 20px;
            transition: all 0.3s ease;
            cursor: pointer;
        }
        
        .upload-area:hover {
            border-color: #667eea;
            background: #f8f9ff;
        }
        
        .upload-area.dragover {
            border-color: #667eea;
            background: #f0f4ff;
        }
        
        .upload-icon {
            font-size: 3rem;
            color: #667eea;
            margin-bottom: 15px;
        }
        
        .upload-text {
            font-size: 1.2rem;
            color: #666;
            margin-bottom: 10px;
        }
        
        .upload-hint {
            font-size: 0.9rem;
            color: #999;
        }
        
        .file-input {
            display: none;
        }
        
        .btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 25px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 1rem;
            transition: all 0.3s ease;
            margin: 5px;
        }
        
        .btn:hover {
            background: #5a6fd8;
            transform: translateY(-2px);
        }
        
        .btn-secondary {
            background: #6c757d;
        }
        
        .btn-secondary:hover {
            background: #5a6268;
        }
        
        .btn-success {
            background: #28a745;
        }
        
        .btn-success:hover {
            background: #218838;
        }
        
        .btn-danger {
            background: #dc3545;
        }
        
        .btn-danger:hover {
            background: #c82333;
        }
        
        .camera-container {
            text-align: center;
            margin: 20px 0;
        }
        
        .camera-preview {
            width: 100%;
            max-width: 640px;
            height: 480px;
            background: #000;
            border-radius: 10px;
            margin: 20px auto;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 1.2rem;
        }
        
        .audio-visualizer {
            width: 100%;
            height: 100px;
            background: #f8f9fa;
            border-radius: 5px;
            margin: 20px 0;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #666;
        }
        
        .conversation-container {
            height: 400px;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
            margin-bottom: 20px;
            overflow-y: auto;
        }
        
        .message {
            margin-bottom: 10px;
            padding: 10px;
            border-radius: 5px;
            max-width: 80%;
        }
        
        .message.user {
            background: #e3f2fd;
            margin-right: 0;
            margin-left: auto;
        }
        
        .message.system {
            background: #f5f5f5;
        }
        
        .message-input {
            display: flex;
            gap: 10px;
        }
        
        .message-input input {
            flex: 1;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 1rem;
        }
        
        .file-list {
            max-height: 300px;
            overflow-y: auto;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
        }
        
        .file-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px;
            border-bottom: 1px solid #eee;
        }
        
        .file-item:last-child {
            border-bottom: none;
        }
        
        .file-info {
            flex: 1;
        }
        
        .file-name {
            font-weight: bold;
            color: #333;
        }
        
        .file-meta {
            font-size: 0.8rem;
            color: #666;
        }
        
        .progress-bar {
            width: 100%;
            height: 20px;
            background: #f0f0f0;
            border-radius: 10px;
            overflow: hidden;
            margin: 10px 0;
        }
        
        .progress-fill {
            height: 100%;
            background: #667eea;
            width: 0%;
            transition: width 0.3s ease;
        }
        
        .status {
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
            font-weight: bold;
        }
        
        .status.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        
        .status.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        
        .status.info {
            background: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }
        
        .language-toggle {
            position: fixed;
            top: 20px;
            left: 20px;
            background: white;
            border: none;
            padding: 10px 15px;
            border-radius: 5px;
            cursor: pointer;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        
        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }
            
            .header h1 {
                font-size: 2rem;
            }
            
            .tabs {
                flex-direction: column;
            }
            
            .camera-preview {
                height: 300px;
            }
        }
    </style>
</head>
<body>
    <button class="language-toggle" onclick="toggleLanguage()">English / العربية</button>
    
    <div class="container">
        <div class="header">
            <h1 id="title">نظام تدريب الوسائط المتقدم</h1>
            <p id="subtitle">Advanced Media Training System for Medical AI</p>
        </div>
        
        <div class="tabs">
            <button class="tab active" onclick="showTab('upload')" id="tab-upload">رفع الملفات</button>
            <button class="tab" onclick="showTab('camera')" id="tab-camera">الكاميرا</button>
            <button class="tab" onclick="showTab('audio')" id="tab-audio">التسجيل الصوتي</button>
            <button class="tab" onclick="showTab('conversation')" id="tab-conversation">المحادثة</button>
            <button class="tab" onclick="showTab('files')" id="tab-files">الملفات</button>
            <button class="tab" onclick="showTab('training')" id="tab-training">التدريب</button>
        </div>
        
        <div class="content">
            <!-- File Upload Section -->
            <div id="upload-section" class="section active">
                <h2 id="upload-title">رفع الملفات</h2>
                <p id="upload-desc">قم برفع الصور والفيديوهات والملفات الصوتية والمستندات</p>
                
                <div class="upload-area" onclick="document.getElementById('file-input').click()" 
                     ondrop="handleDrop(event)" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)">
                    <div class="upload-icon">📁</div>
                    <div class="upload-text" id="upload-text">اسحب الملفات هنا أو انقر للاختيار</div>
                    <div class="upload-hint" id="upload-hint">يدعم: JPG, PNG, MP4, MP3, PDF, DOC, TXT</div>
                </div>
                
                <input type="file" id="file-input" class="file-input" multiple accept="*/*" onchange="handleFileSelect(event)">
                
                <div class="progress-bar" id="upload-progress" style="display: none;">
                    <div class="progress-fill" id="progress-fill"></div>
                </div>
                
                <div id="upload-status"></div>
                
                <div class="file-list" id="uploaded-files"></div>
            </div>
            
            <!-- Camera Section -->
            <div id="camera-section" class="section">
                <h2 id="camera-title">الكاميرا</h2>
                <p id="camera-desc">التقاط الصور باستخدام كاميرا الويب</p>
                
                <div class="camera-container">
                    <div class="camera-preview" id="camera-preview">
                        <div id="camera-status">انقر على "تشغيل الكاميرا" للبدء</div>
                    </div>
                    
                    <button class="btn" id="start-camera-btn" onclick="startCamera()">تشغيل الكاميرا</button>
                    <button class="btn btn-success" id="capture-btn" onclick="captureImage()" style="display: none;">التقاط صورة</button>
                    <button class="btn btn-danger" id="stop-camera-btn" onclick="stopCamera()" style="display: none;">إيقاف الكاميرا</button>
                </div>
                
                <div id="camera-status-msg"></div>
            </div>
            
            <!-- Audio Section -->
            <div id="audio-section" class="section">
                <h2 id="audio-title">التسجيل الصوتي</h2>
                <p id="audio-desc">تسجيل الصوت وتحويله إلى نص</p>
                
                <div class="audio-visualizer" id="audio-visualizer">
                    <div id="audio-status">انقر على "بدء التسجيل" للبدء</div>
                </div>
                
                <button class="btn" id="start-audio-btn" onclick="startAudioRecording()">بدء التسجيل</button>
                <button class="btn btn-danger" id="stop-audio-btn" onclick="stopAudioRecording()" style="display: none;">إيقاف التسجيل</button>
                
                <div id="audio-status-msg"></div>
                
                <div id="transcription-result" style="margin-top: 20px;"></div>
            </div>
            
            <!-- Conversation Section -->
            <div id="conversation-section" class="section">
                <h2 id="conversation-title">المحادثة النصية</h2>
                <p id="conversation-desc">محادثة تفاعلية مع الذكاء الاصطناعي</p>
                
                <div class="conversation-container" id="conversation-container"></div>
                
                <div class="message-input">
                    <input type="text" id="message-input" placeholder="اكتب رسالتك هنا..." onkeypress="handleMessageKeyPress(event)">
                    <button class="btn" onclick="sendMessage()">إرسال</button>
                </div>
                
                <button class="btn btn-secondary" onclick="startNewConversation()">محادثة جديدة</button>
            </div>
            
            <!-- Files Section -->
            <div id="files-section" class="section">
                <h2 id="files-title">الملفات المرفوعة</h2>
                <p id="files-desc">عرض وإدارة جميع الملفات المرفوعة</p>
                
                <div class="file-list" id="files-list">
                    <div style="text-align: center; color: #666; padding: 20px;">جاري تحميل الملفات...</div>
                </div>
                
                <button class="btn" onclick="refreshFiles()">تحديث القائمة</button>
            </div>
            
            <!-- Training Section -->
            <div id="training-section" class="section">
                <h2 id="training-title">تدريب النماذج</h2>
                <p id="training-desc">تدريب نماذج الذكاء الاصطناعي على البيانات المرفوعة</p>
                
                <div style="margin: 20px 0;">
                    <label for="model-type">نوع النموذج:</label>
                    <select id="model-type" style="padding: 10px; margin: 10px; border-radius: 5px;">
                        <option value="image_classification">تصنيف الصور</option>
                        <option value="object_detection">كشف الأجسام</option>
                        <option value="speech_recognition">التعرف على الكلام</option>
                        <option value="text_classification">تصنيف النصوص</option>
                    </select>
                </div>
                
                <button class="btn btn-success" onclick="startTraining()">بدء التدريب</button>
                
                <div id="training-status"></div>
                
                <div class="progress-bar" id="training-progress" style="display: none;">
                    <div class="progress-fill" id="training-progress-fill"></div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let currentLanguage = 'ar';
        let currentSessionId = null;
        let isRecording = false;
        
        // Language translations
        const translations = {
            ar: {
                title: 'نظام تدريب الوسائط المتقدم',
                subtitle: 'Advanced Media Training System for Medical AI',
                'tab-upload': 'رفع الملفات',
                'tab-camera': 'الكاميرا',
                'tab-audio': 'التسجيل الصوتي',
                'tab-conversation': 'المحادثة',
                'tab-files': 'الملفات',
                'tab-training': 'التدريب',
                'upload-title': 'رفع الملفات',
                'upload-desc': 'قم برفع الصور والفيديوهات والملفات الصوتية والمستندات',
                'upload-text': 'اسحب الملفات هنا أو انقر للاختيار',
                'upload-hint': 'يدعم: JPG, PNG, MP4, MP3, PDF, DOC, TXT',
                'camera-title': 'الكاميرا',
                'camera-desc': 'التقاط الصور باستخدام كاميرا الويب',
                'audio-title': 'التسجيل الصوتي',
                'audio-desc': 'تسجيل الصوت وتحويله إلى نص',
                'conversation-title': 'المحادثة النصية',
                'conversation-desc': 'محادثة تفاعلية مع الذكاء الاصطناعي',
                'files-title': 'الملفات المرفوعة',
                'files-desc': 'عرض وإدارة جميع الملفات المرفوعة',
                'training-title': 'تدريب النماذج',
                'training-desc': 'تدريب نماذج الذكاء الاصطناعي على البيانات المرفوعة'
            },
            en: {
                title: 'Advanced Media Training System',
                subtitle: 'Advanced Media Training System for Medical AI',
                'tab-upload': 'File Upload',
                'tab-camera': 'Camera',
                'tab-audio': 'Audio Recording',
                'tab-conversation': 'Conversation',
                'tab-files': 'Files',
                'tab-training': 'Training',
                'upload-title': 'File Upload',
                'upload-desc': 'Upload images, videos, audio files and documents',
                'upload-text': 'Drag files here or click to select',
                'upload-hint': 'Supports: JPG, PNG, MP4, MP3, PDF, DOC, TXT',
                'camera-title': 'Camera',
                'camera-desc': 'Capture images using web camera',
                'audio-title': 'Audio Recording',
                'audio-desc': 'Record audio and convert to text',
                'conversation-title': 'Text Conversation',
                'conversation-desc': 'Interactive conversation with AI',
                'files-title': 'Uploaded Files',
                'files-desc': 'View and manage all uploaded files',
                'training-title': 'Model Training',
                'training-desc': 'Train AI models on uploaded data'
            }
        };
        
        function toggleLanguage() {
            currentLanguage = currentLanguage === 'ar' ? 'en' : 'ar';
            document.documentElement.lang = currentLanguage;
            document.documentElement.dir = currentLanguage === 'ar' ? 'rtl' : 'ltr';
            updateLanguage();
        }
        
        function updateLanguage() {
            const lang = translations[currentLanguage];
            for (const [key, value] of Object.entries(lang)) {
                const element = document.getElementById(key);
                if (element) {
                    element.textContent = value;
                }
            }
        }
        
        function showTab(tabName) {
            // Hide all sections
            document.querySelectorAll('.section').forEach(section => {
                section.classList.remove('active');
            });
            
            // Remove active class from all tabs
            document.querySelectorAll('.tab').forEach(tab => {
                tab.classList.remove('active');
            });
            
            // Show selected section
            document.getElementById(tabName + '-section').classList.add('active');
            
            // Add active class to selected tab
            document.getElementById('tab-' + tabName).classList.add('active');
            
            // Load data for specific tabs
            if (tabName === 'files') {
                loadFiles();
            }
        }
        
        // File Upload Functions
        function handleFileSelect(event) {
            const files = event.target.files;
            uploadFiles(files);
        }
        
        function handleDrop(event) {
            event.preventDefault();
            const files = event.dataTransfer.files;
            uploadFiles(files);
        }
        
        function handleDragOver(event) {
            event.preventDefault();
            event.currentTarget.classList.add('dragover');
        }
        
        function handleDragLeave(event) {
            event.currentTarget.classList.remove('dragover');
        }
        
        async function uploadFiles(files) {
            const progressBar = document.getElementById('upload-progress');
            const progressFill = document.getElementById('progress-fill');
            const statusDiv = document.getElementById('upload-status');
            
            progressBar.style.display = 'block';
            statusDiv.innerHTML = '<div class="status info">جاري رفع الملفات...</div>';
            
            for (let i = 0; i < files.length; i++) {
                const file = files[i];
                const formData = new FormData();
                formData.append('file', file);
                
                try {
                    const response = await fetch('/media/upload', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        showStatus('success', `تم رفع الملف: ${file.name}`);
                        addFileToList(result);
                    } else {
                        showStatus('error', `فشل في رفع الملف: ${file.name}`);
                    }
                    
                    // Update progress
                    const progress = ((i + 1) / files.length) * 100;
                    progressFill.style.width = progress + '%';
                    
                } catch (error) {
                    showStatus('error', `خطأ في رفع الملف: ${file.name}`);
                }
            }
            
            setTimeout(() => {
                progressBar.style.display = 'none';
                progressFill.style.width = '0%';
            }, 2000);
        }
        
        function addFileToList(fileInfo) {
            const filesList = document.getElementById('uploaded-files');
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.innerHTML = `
                <div class="file-info">
                    <div class="file-name">${fileInfo.filename}</div>
                    <div class="file-meta">النوع: ${fileInfo.file_type} | الحجم: ${formatFileSize(fileInfo.processing_result.file_size)}</div>
                </div>
                <button class="btn btn-secondary" onclick="processFile('${fileInfo.file_path}', '${fileInfo.file_type}')">معالجة</button>
            `;
            filesList.appendChild(fileItem);
        }
        
        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        }
        
        // Camera Functions
        async function startCamera() {
            try {
                const response = await fetch('/media/camera/start', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({camera_index: 0})
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('camera-status').textContent = 'الكاميرا تعمل';
                    document.getElementById('start-camera-btn').style.display = 'none';
                    document.getElementById('capture-btn').style.display = 'inline-block';
                    document.getElementById('stop-camera-btn').style.display = 'inline-block';
                    showStatus('success', 'تم تشغيل الكاميرا بنجاح');
                } else {
                    showStatus('error', 'فشل في تشغيل الكاميرا');
                }
            } catch (error) {
                showStatus('error', 'خطأ في تشغيل الكاميرا');
            }
        }
        
        async function captureImage() {
            try {
                const response = await fetch('/media/camera/capture', {
                    method: 'POST'
                });
                
                const result = await response.json();
                
                if (result.success) {
                    showStatus('success', 'تم التقاط الصورة بنجاح');
                    addFileToList(result);
                } else {
                    showStatus('error', 'فشل في التقاط الصورة');
                }
            } catch (error) {
                showStatus('error', 'خطأ في التقاط الصورة');
            }
        }
        
        async function stopCamera() {
            try {
                const response = await fetch('/media/camera/stop', {
                    method: 'POST'
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('camera-status').textContent = 'انقر على "تشغيل الكاميرا" للبدء';
                    document.getElementById('start-camera-btn').style.display = 'inline-block';
                    document.getElementById('capture-btn').style.display = 'none';
                    document.getElementById('stop-camera-btn').style.display = 'none';
                    showStatus('success', 'تم إيقاف الكاميرا');
                }
            } catch (error) {
                showStatus('error', 'خطأ في إيقاف الكاميرا');
            }
        }
        
        // Audio Functions
        async function startAudioRecording() {
            try {
                const response = await fetch('/media/audio/start', {
                    method: 'POST'
                });
                
                const result = await response.json();
                
                if (result.success) {
                    isRecording = true;
                    document.getElementById('audio-status').textContent = 'جاري التسجيل...';
                    document.getElementById('start-audio-btn').style.display = 'none';
                    document.getElementById('stop-audio-btn').style.display = 'inline-block';
                    showStatus('success', 'تم بدء التسجيل الصوتي');
                } else {
                    showStatus('error', 'فشل في بدء التسجيل');
                }
            } catch (error) {
                showStatus('error', 'خطأ في بدء التسجيل');
            }
        }
        
        async function stopAudioRecording() {
            try {
                const response = await fetch('/media/audio/stop', {
                    method: 'POST'
                });
                
                const result = await response.json();
                
                if (result.success) {
                    isRecording = false;
                    document.getElementById('audio-status').textContent = 'تم إيقاف التسجيل';
                    document.getElementById('start-audio-btn').style.display = 'inline-block';
                    document.getElementById('stop-audio-btn').style.display = 'none';
                    showStatus('success', 'تم إيقاف التسجيل الصوتي');
                    
                    // Process audio for transcription
                    await processAudio(result.file_path);
                }
            } catch (error) {
                showStatus('error', 'خطأ في إيقاف التسجيل');
            }
        }
        
        async function processAudio(audioPath) {
            try {
                const response = await fetch('/media/process/audio', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        audio_path: audioPath,
                        processing_type: 'speech_recognition'
                    })
                });
                
                const result = await response.json();
                
                if (result.speech_text) {
                    document.getElementById('transcription-result').innerHTML = `
                        <div class="status success">
                            <strong>النص المحول:</strong><br>
                            ${result.speech_text}
                        </div>
                    `;
                }
            } catch (error) {
                showStatus('error', 'خطأ في معالجة الصوت');
            }
        }
        
        // Conversation Functions
        async function startNewConversation() {
            try {
                const response = await fetch('/media/conversation/start', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        participants: ['user', 'ai'],
                        topic: 'Medical AI Consultation'
                    })
                });
                
                const result = await response.json();
                currentSessionId = result.session_id;
                
                document.getElementById('conversation-container').innerHTML = '';
                addMessage('system', 'تم بدء محادثة جديدة. كيف يمكنني مساعدتك؟');
                
                showStatus('success', 'تم بدء محادثة جديدة');
            } catch (error) {
                showStatus('error', 'خطأ في بدء المحادثة');
            }
        }
        
        function addMessage(sender, content) {
            const container = document.getElementById('conversation-container');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${sender}`;
            messageDiv.textContent = content;
            container.appendChild(messageDiv);
            container.scrollTop = container.scrollHeight;
        }
        
        function handleMessageKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        async function sendMessage() {
            const input = document.getElementById('message-input');
            const message = input.value.trim();
            
            if (!message) return;
            
            if (!currentSessionId) {
                await startNewConversation();
            }
            
            addMessage('user', message);
            input.value = '';
            
            try {
                const response = await fetch('/media/conversation/add', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        session_id: currentSessionId,
                        message: message,
                        sender: 'user',
                        type: 'text'
                    })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    // Simulate AI response
                    setTimeout(() => {
                        const aiResponse = generateAIResponse(message);
                        addMessage('system', aiResponse);
                    }, 1000);
                }
            } catch (error) {
                showStatus('error', 'خطأ في إرسال الرسالة');
            }
        }
        
        function generateAIResponse(message) {
            const responses = [
                'أفهم سؤالك. دعني أساعدك في ذلك.',
                'هذا سؤال مهم. إليك الإجابة:',
                'بناءً على البيانات المتاحة، يمكنني أن أقول:',
                'هذا يتطلب مزيداً من التحليل. دعني أفحص ذلك.',
                'شكراً لسؤالك. إليك ما وجدته:'
            ];
            return responses[Math.floor(Math.random() * responses.length)];
        }
        
        // Files Functions
        async function loadFiles() {
            try {
                const response = await fetch('/media/files/list');
                const files = await response.json();
                
                const filesList = document.getElementById('files-list');
                filesList.innerHTML = '';
                
                if (files.length === 0) {
                    filesList.innerHTML = '<div style="text-align: center; color: #666; padding: 20px;">لا توجد ملفات مرفوعة</div>';
                    return;
                }
                
                files.forEach(file => {
                    const fileItem = document.createElement('div');
                    fileItem.className = 'file-item';
                    fileItem.innerHTML = `
                        <div class="file-info">
                            <div class="file-name">${file.name}</div>
                            <div class="file-meta">النوع: ${file.type} | الحجم: ${formatFileSize(file.size)}</div>
                        </div>
                        <button class="btn btn-secondary" onclick="downloadFile('${file.path}')">تحميل</button>
                    `;
                    filesList.appendChild(fileItem);
                });
            } catch (error) {
                showStatus('error', 'خطأ في تحميل الملفات');
            }
        }
        
        function refreshFiles() {
            loadFiles();
        }
        
        function downloadFile(filePath) {
            window.open(`/media/files/download?path=${encodeURIComponent(filePath)}`, '_blank');
        }
        
        // Training Functions
        async function startTraining() {
            const modelType = document.getElementById('model-type').value;
            const progressBar = document.getElementById('training-progress');
            const progressFill = document.getElementById('training-progress-fill');
            const statusDiv = document.getElementById('training-status');
            
            progressBar.style.display = 'block';
            statusDiv.innerHTML = '<div class="status info">جاري بدء التدريب...</div>';
            
            try {
                const response = await fetch('/media/training/start', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        model_type: modelType,
                        training_data: []
                    })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    showStatus('success', 'تم بدء التدريب بنجاح');
                    
                    // Simulate training progress
                    let progress = 0;
                    const interval = setInterval(() => {
                        progress += Math.random() * 10;
                        if (progress >= 100) {
                            progress = 100;
                            clearInterval(interval);
                            showStatus('success', 'تم الانتهاء من التدريب');
                        }
                        progressFill.style.width = progress + '%';
                    }, 1000);
                } else {
                    showStatus('error', 'فشل في بدء التدريب');
                }
            } catch (error) {
                showStatus('error', 'خطأ في بدء التدريب');
            }
        }
        
        // Utility Functions
        function showStatus(type, message) {
            const statusDiv = document.getElementById('upload-status');
            statusDiv.innerHTML = `<div class="status ${type}">${message}</div>`;
            
            setTimeout(() => {
                statusDiv.innerHTML = '';
            }, 5000);
        }
        
        async function processFile(filePath, fileType) {
            try {
                let endpoint = '';
                let processingType = '';
                
                if (fileType === 'images') {
                    endpoint = '/media/process/image';
                    processingType = 'object_detection';
                } else if (fileType === 'audio') {
                    endpoint = '/media/process/audio';
                    processingType = 'speech_recognition';
                } else if (fileType === 'video') {
                    endpoint = '/media/process/video';
                    processingType = 'frame_extraction';
                }
                
                if (endpoint) {
                    const response = await fetch(endpoint, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            [fileType.slice(0, -1) + '_path']: filePath,
                            processing_type: processingType
                        })
                    });
                    
                    const result = await response.json();
                    showStatus('success', `تمت معالجة الملف: ${JSON.stringify(result)}`);
                }
            } catch (error) {
                showStatus('error', 'خطأ في معالجة الملف');
            }
        }
        
        // Initialize
        document.addEventListener('DOMContentLoaded', function() {
            updateLanguage();
            loadFiles();
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Main media interface"""
    return MEDIA_INTERFACE_HTML

@app.route('/media/files/download')
def download_file():
    """Download file"""
    file_path = request.args.get('path')
    if file_path and os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

@app.route('/api/health')
def health():
    """Health check"""
    return jsonify({'status': 'healthy', 'service': 'media_interface'})

if __name__ == '__main__':
    # Initialize media system
    media_system = get_media_system()
    
    # Run the web interface
    app.run(host='0.0.0.0', port=5005, debug=True) 