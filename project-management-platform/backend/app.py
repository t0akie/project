from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

# 创建Flask应用
app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False  # 确保中文正常显示
CORS(app)  # 允许前端跨域访问

# 模拟项目数据
projects = [
    {
        'id': 1,
        'name': '公司官网重构',
        'description': '使用Vue3重构公司官网前端',
        'status': '进行中',
        'progress': 65,
        'manager': '张三',
        'created_at': '2024-01-15'
    },
    {
        'id': 2, 
        'name': '移动App开发',
        'description': '开发iOS和Android客户端',
        'status': '规划中',
        'progress': 20,
        'manager': '李四',
        'created_at': '2024-01-20'
    }
]

# 模拟任务数据
tasks = [
    {
        'id': 1,
        'title': '设计系统搭建',
        'description': '建立统一的设计规范',
        'status': '已完成',
        'priority': '高',
        'assignee': '张三',
        'project_id': 1,
        'due_date': '2024-02-01'
    },
    {
        'id': 2,
        'title': '前端组件开发', 
        'description': '开发可复用UI组件',
        'status': '进行中',
        'priority': '中',
        'assignee': '李四',
        'project_id': 1,
        'due_date': '2024-02-15'
    },
    {
        'id': 3,
        'title': '后端API优化',
        'description': '优化后端API性能和响应时间',
        'status': '已延期',
        'priority': '高',
        'assignee': '王五',
        'project_id': 2,
        'due_date': '2024-01-10'
    }
]

# 首页
@app.route('/')
def hello():
    return '项目管理平台后端运行正常！'

# 测试API
@app.route('/api/test')
def test_api():
    return jsonify({
        'message': 'API工作正常',
        'status': 'success'
    })

# 获取项目列表API
@app.route('/api/projects', methods=['GET'])
def get_projects():
    return jsonify({
        'success': True,
        'data': projects,
        'total': len(projects)
    })

# 获取单个项目详情API
@app.route('/api/projects/<int:project_id>', methods=['GET'])
def get_project(project_id):
    """获取单个项目详情"""
    project = next((p for p in projects if p['id'] == project_id), None)
    
    if project:
        return jsonify({
            'success': True,
            'data': project
        })
    else:
        return jsonify({
            'success': False,
            'message': '项目不存在'
        }), 404

# 创建新项目API
@app.route('/api/projects', methods=['POST'])
def create_project():
    data = request.get_json()
    
    # 生成新项目ID
    new_id = max([p['id'] for p in projects]) + 1 if projects else 1
    
    new_project = {
        'id': new_id,
        'name': data.get('name', '未命名项目'),
        'description': data.get('description', ''),
        'status': data.get('status', '规划中'),
        'progress': data.get('progress', 0),
        'manager': data.get('manager', '未分配'),
        'created_at': datetime.now().strftime('%Y-%m-%d')
    }
    
    projects.append(new_project)
    
    return jsonify({
        'success': True,
        'message': '项目创建成功',
        'data': new_project
    })

# 更新项目API - 只保留这一个
@app.route('/api/projects/<int:project_id>', methods=['PUT'])
def update_project(project_id):
    """更新项目信息"""
    data = request.get_json()
    project = next((p for p in projects if p['id'] == project_id), None)
    
    if not project:
        return jsonify({
            'success': False,
            'message': '项目不存在'
        }), 404
    
    # 更新项目字段
    if 'name' in data:
        project['name'] = data['name']
    if 'description' in data:
        project['description'] = data['description']
    if 'status' in data:
        project['status'] = data['status']
    if 'progress' in data:
        project['progress'] = data['progress']
    if 'manager' in data:
        project['manager'] = data['manager']
    
    return jsonify({
        'success': True,
        'message': '项目更新成功',
        'data': project
    })

# 获取任务列表API - 只保留这一个
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    return jsonify({
        'success': True,
        'data': tasks,
        'total': len(tasks)
    })

# 创建新任务API
@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    
    # 生成新任务ID
    new_id = max([t['id'] for t in tasks]) + 1 if tasks else 1
    
    new_task = {
        'id': new_id,
        'title': data.get('title', '未命名任务'),
        'description': data.get('description', ''),
        'status': data.get('status', '待处理'),
        'priority': data.get('priority', '中'),
        'assignee': data.get('assignee', '未分配'),
        'project_id': data.get('project_id', 1),
        'due_date': data.get('due_date', '')
    }
    
    tasks.append(new_task)
    
    return jsonify({
        'success': True,
        'message': '任务创建成功',
        'data': new_task
    })

# 更新任务状态API
@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    
    # 查找任务
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        return jsonify({
            'success': False,
            'message': '任务不存在'
        }), 404
    
    # 更新任务字段
    if 'status' in data:
        task['status'] = data['status']
    if 'priority' in data:
        task['priority'] = data['priority']
    if 'assignee' in data:
        task['assignee'] = data['assignee']
    if 'due_date' in data:
        task['due_date'] = data['due_date']
    if 'title' in data:
        task['title'] = data['title']
    if 'description' in data:
        task['description'] = data['description']
    
    return jsonify({
        'success': True,
        'message': '任务更新成功',
        'data': task
    })

# 删除项目API
@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    """删除项目"""
    global projects
    project = next((p for p in projects if p['id'] == project_id), None)
    
    if not project:
        return jsonify({
            'success': False,
            'message': '项目不存在'
        }), 404
    
    # 删除项目
    projects = [p for p in projects if p['id'] != project_id]
    
    # 同时删除项目相关的任务
    global tasks
    tasks = [t for t in tasks if t['project_id'] != project_id]
    
    return jsonify({
        'success': True,
        'message': '项目删除成功'
    })

# 删除任务API
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """删除任务"""
    global tasks
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        return jsonify({
            'success': False,
            'message': '任务不存在'
        }), 404
    
    # 删除任务
    tasks = [t for t in tasks if t['id'] != task_id]
    
    return jsonify({
        'success': True,
        'message': '任务删除成功'
    })

# 获取平台统计信息
@app.route('/api/stats', methods=['GET'])
def get_stats():
    # 项目统计
    total_projects = len(projects)
    completed_projects = len([p for p in projects if p['status'] == '已完成'])
    in_progress_projects = len([p for p in projects if p['status'] == '进行中'])
    
    # 任务统计
    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t['status'] == '已完成'])
    in_progress_tasks = len([t for t in tasks if t['status'] == '进行中'])
    pending_tasks = len([t for t in tasks if t['status'] == '待处理'])
    
    return jsonify({
        'success': True,
        'data': {
            'projects': {
                'total': total_projects,
                'completed': completed_projects,
                'in_progress': in_progress_projects,
                'planning': total_projects - completed_projects - in_progress_projects
            },
            'tasks': {
                'total': total_tasks,
                'completed': completed_tasks,
                'in_progress': in_progress_tasks,
                'pending': pending_tasks
            }
        }
    })

# 健康检查端点
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'projects_count': len(projects),
        'tasks_count': len(tasks)
    })

if __name__ == '__main__':
    print('🚀 启动项目管理平台服务器...')
    print('🌐 请访问 http://localhost:5000')
    print('📊 项目列表 API - http://localhost:5000/api/projects')
    print('✅ 任务列表 API - http://localhost:5000/api/tasks')
    print('📈 统计信息 API - http://localhost:5000/api/stats')
    print('➕ 创建项目 API - POST http://localhost:5000/api/projects')
    print('➕ 创建任务 API - POST http://localhost:5000/api/tasks')
    print('🔧 项目详情 API - GET http://localhost:5000/api/projects/<id>')
    app.run(debug=True, port=5000)