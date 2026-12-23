from app import app

if __name__ == "__main__":
    print("=" * 60)
    print(" Zera Desk AI (TeleAssist) is starting...")
    print(" Open http://localhost:5000 in your browser")
    print("=" * 60)
    app.run(debug=True, host="0.0.0.0", port=5000)
