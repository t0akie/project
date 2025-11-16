from flask import Flask
app = Flask(__name__)

@app.route('/')
def hello():
    return 'Flask安装成功！项目管理平台后端准备就绪！'

if __name__ == '__main__':
    print("🎉 Flask测试服务器启动中...")
    print("🌐 请在浏览器访问: http://localhost:5000")
    app.run(debug=True)