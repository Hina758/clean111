import os
from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from functools import wraps

# --- 앱 설정 ---
app = Flask(__name__)
# 세션 데이터를 암호화하기 위한 시크릿 키입니다. 실제 운영 시에는 더 복잡한 값으로 변경하세요.
app.secret_key = 'supersecretkey'
# 데이터베이스 설정. 'instance' 폴더 안에 'tasks.db' 파일로 데이터가 저장됩니다.
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# --- 데이터베이스 모델 ---
# 청소 구역 정보를 저장할 테이블 모델
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tool = db.Column(db.String(50), nullable=False)  # 청소 도구 (빗자루, 대걸레)
    area = db.Column(db.String(100), nullable=False) # 청소 구역 (교실, 복도, 공동)
    count = db.Column(db.Integer, nullable=False)    # 담당 인원
    status = db.Column(db.String(20), default='gray') # 상태 (gray, red, yellow, green)

    def to_dict(self):
        return {
            'id': self.id,
            'tool': self.tool,
            'area': self.area,
            'count': self.count,
            'status': self.status,
            'full_name': f"{self.tool} ({self.area} {self.count})"
        }

# --- 관리자 로그인 ---
# 관리자 계정 정보 (보안을 위해 환경 변수 사용을 권장합니다)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'password' # 실제 운영 시에는 복잡한 비밀번호로 변경하세요.

# 로그인이 필요한 페이지를 위한 데코레이터
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- 웹 페이지 라우팅 ---
# 학생용 메인 페이지 (청소 체크)
@app.route('/')
def index():
    tasks = Task.query.all()
    tasks_by_tool = {
        '빗자루': [t.to_dict() for t in tasks if t.tool == '빗자루'],
        '대걸레': [t.to_dict() for t in tasks if t.tool == '대걸레']
    }
    return render_template('index.html', tasks_by_tool=tasks_by_tool)

# 관리자 로그인 페이지
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'] == ADMIN_USERNAME and request.form['password'] == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            error = '아이디 또는 비밀번호가 올바르지 않습니다.'
    return render_template('login.html', error=error)

# 관리자 확인 페이지
@app.route('/admin')
@login_required
def admin():
    tasks = Task.query.all()
    tasks_by_tool = {
        '빗자루': [t.to_dict() for t in tasks if t.tool == '빗자루'],
        '대걸레': [t.to_dict() for t in tasks if t.tool == '대걸레']
    }
    return render_template('admin.html', tasks_by_tool=tasks_by_tool)

# 로그아웃
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

# --- API ---
# 청소 상태 업데이트 API
@app.route('/api/task/update/<int:task_id>', methods=['POST'])
def update_task_status(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.json
    new_status = data.get('status')
    
    if new_status in ['red', 'yellow', 'green']:
        # 현재 상태와 같으면 'gray' (기본값)로 변경 (토글 기능)
        if task.status == new_status:
            task.status = 'gray'
        else:
            task.status = new_status
        
        db.session.commit()
        return jsonify({'success': True, 'new_status': task.status})
        
    return jsonify({'success': False, 'message': 'Invalid status'}), 400


# --- 앱 초기화 ---
# 초기 데이터 설정 함수
def setup_database(app):
    with app.app_context():
        db.create_all()
        # 데이터가 비어있을 때만 초기 데이터 추가
        if Task.query.count() == 0:
            initial_tasks = [
                Task(tool='빗자루', area='교실', count=3),
                Task(tool='빗자루', area='복도', count=1),
                Task(tool='빗자루', area='공동', count=2),
                Task(tool='대걸레', area='교실', count=2),
                Task(tool='대걸레', area='복도', count=1),
                Task(tool='대걸레', area='공동', count=2),
            ]
            db.session.bulk_save_objects(initial_tasks)
            db.session.commit()
            print("초기 데이터가 성공적으로 추가되었습니다.")

# 앱 실행
if __name__ == '__main__':
    setup_database(app)
    # Render.com 배포 시 포트 번호는 자동으로 0.0.0.0으로 설정됩니다.
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
