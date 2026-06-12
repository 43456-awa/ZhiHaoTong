@echo off
chcp 65001 >nul
echo ========================================
echo   智号通 ZhiHaoTong - AI内容运营分析
echo ========================================
echo.
echo 正在启动应用...
echo.
cd /d "C:\Users\jwx26\Desktop\create"
streamlit run app.py --server.port 8501
pause
