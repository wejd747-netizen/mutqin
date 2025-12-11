from flask import Flask, render_template, request, redirect, url_for
import cv2
import numpy as np
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'image' not in request.files:
        return render_template('index.html', result='error', reasons=['لم يتم رفع أي صورة'])
    
    file = request.files['image']
    if file.filename == '':
        return render_template('index.html', result='error', reasons=['لم يتم اختيار أي ملف'])
    
    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        
        img = cv2.imread(filepath)
        if img is None:
            os.remove(filepath)
            return render_template('index.html', result='error', reasons=['فشل قراءة الصورة'])
        
        rejection_reasons = []
        
        # تم تعطيل فحص نسبة الأبعاد بناءً على طلب المستخدم
        # height, width = img.shape[:2]
        # aspect_ratio = width / height
        # if not (aspect_ratio > 0.75 and aspect_ratio < 0.85):
        #     rejection_reasons.append('الأبعاد غير متوافقة (يجب أن تكون قريبة من 4:5)')
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        if laplacian_var <= 150:
            rejection_reasons.append('الصورة غير حادة (ضبابية)')
        
        mean_intensity = np.mean(gray)
        if not (mean_intensity > 100 and mean_intensity < 170):
            rejection_reasons.append('الإضاءة غير مناسبة (صورة مظلمة جداً أو فاتحة جداً)')
        
        os.remove(filepath)
        
        if rejection_reasons:
            return render_template('index.html', result='rejected', reasons=rejection_reasons)
        else:
            return redirect(url_for('mock_processing'))

@app.route('/mock_processing')
def mock_processing():
    return render_template('mock_processing.html')

@app.route('/success')
def success():
    return render_template('success.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
