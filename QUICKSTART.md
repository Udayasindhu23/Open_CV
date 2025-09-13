# 🚀 Quick Start Guide

Get up and running with the AI-Powered Defect Detection System in minutes!

## ⚡ 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Test Installation
```bash
python test_installation.py
```

### 3. Run Demo (Optional)
```bash
python demo.py
```

### 4. Launch Application
```bash
python run.py
```
*Or alternatively:*
```bash
streamlit run app.py
```

### 5. Open Browser
Navigate to: `http://localhost:8501`

## 🎯 First Steps

### Upload an Image
1. Go to **📂 Image Upload** tab
2. Click "Choose an image file"
3. Select any image (PNG, JPG, etc.)
4. Watch the magic happen! ✨

### Try Live Detection
1. Go to **🎥 Live Detection** tab
2. Click "▶️ Start Live Detection"
3. Point your camera at objects
4. See real-time defect detection

### Explore Analytics
1. Check **📊 Analytics** for charts
2. View **📝 History** for past detections
3. Generate PDF reports

## 🔧 Configuration Tips

### For Better Detection
- **High contrast images**: Work best
- **Good lighting**: Essential for webcam
- **Stable camera**: Reduces false positives
- **Clean backgrounds**: Improves accuracy

### Sensitivity Settings
- **Low (0.1-0.3)**: High precision, may miss subtle defects
- **Medium (0.4-0.6)**: Balanced (recommended)
- **High (0.7-1.0)**: High sensitivity, may detect noise

### Detection Methods
- **Canny Edge**: Best for cracks and scratches
- **Contour Analysis**: Good for shape defects
- **Color-based**: Perfect for stains and discoloration
- **Combined**: Most comprehensive (recommended)

## 🆘 Troubleshooting

### Common Issues

**"Webcam not working"**
- Check camera permissions
- Try different camera index in code
- Ensure no other apps are using camera

**"Poor detection results"**
- Adjust sensitivity settings
- Try different detection methods
- Ensure good image quality

**"App won't start"**
- Run `python test_installation.py`
- Check all dependencies installed
- Try `pip install --upgrade -r requirements.txt`

**"Slow performance"**
- Reduce image size
- Lower webcam resolution
- Close other applications

### Getting Help
- Check the full [README.md](README.md)
- Run the test script: `python test_installation.py`
- Try the demo: `python demo.py`

## 🎉 You're Ready!

The system is now running and ready to detect defects in your images and live video feeds. Experiment with different settings and detection methods to find what works best for your specific use case.

Happy detecting! 🔍✨
