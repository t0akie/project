<template>
  <div class="dashboard">
    <!-- 欢迎区域 -->
    <div class="welcome-section">
      <div class="welcome-content">
        <h1>欢迎回来！</h1>
        <p>今天是 {{ currentDate }}，您有 {{ todayTasksCount }} 个任务需要关注</p>
      </div>
      <div class="quick-stats">
        <div class="stat-item">
          <span class="stat-label">进行中项目</span>
          <span class="stat-value">{{ stats.projects.in_progress }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">待处理任务</span>
          <span class="stat-value">{{ stats.tasks.pending }}</span>
        </div>
      </div>
    </div>

    <!-- 主要统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card primary">
        <div class="stat-icon">📊</div>
        <div class="stat-content">
          <div class="stat-number">{{ stats.projects.total }}</div>
          <div class="stat-label">总项目数</div>
        </div>
        <div class="stat-trend">+2 本周</div>
      </div>

      <div class="stat-card success">
        <div class="stat-icon">✅</div>
        <div class="stat-content">
          <div class="stat-number">{{ stats.tasks.completed }}</div>
          <div class="stat-label">已完成任务</div>
        </div>
        <div class="stat-trend">{{ completionRate }}% 完成率</div>
      </div>

      <div class="stat-card warning">
        <div class="stat-icon">🔄</div>
        <div class="stat-content">
          <div class="stat-number">{{ stats.tasks.in_progress }}</div>
          <div class="stat-label">进行中任务</div>
        </div>
        <div class="stat-trend">{{ inProgressRate }}% 进行中</div>
      </div>

      <div class="stat-card danger">
        <div class="stat-icon">⏰</div>
        <div class="stat-content">
          <div class="stat-number">{{ todayDeadlines }}</div>
          <div class="stat-label">今日截止</div>
        </div>
        <div class="stat-trend">需及时处理</div>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 左侧：项目进度和任务分布 -->
      <div class="left-column">
        <!-- 项目进度概览 -->
        <div class="chart-section">
          <div class="section-header">
            <h3>项目进度概览</h3>
            <button class="btn-view-all" @click="$router.push('/projects')">查看全部</button>
          </div>
          <div class="projects-progress">
            <div 
              v-for="project in recentProjects" 
              :key="project.id" 
              class="project-progress-item"
            >
              <div class="project-info">
                <h4>{{ project.name }}</h4>
                <span class="project-manager">{{ project.manager }}</span>
              </div>
              <div class="progress-container">
                <div class="progress-bar">
                  <div 
                    class="progress-fill" 
                    :style="{ width: project.progress + '%' }"
                    :class="getProgressClass(project.progress)"
                  ></div>
                </div>
                <span class="progress-text">{{ project.progress }}%</span>
              </div>
              <div class="project-status" :class="project.status">
                {{ project.status }}
              </div>
            </div>
          </div>
        </div>

        <!-- 任务状态分布 -->
        <div class="chart-section">
          <div class="section-header">
            <h3>任务状态分布</h3>
          </div>
          <div class="status-chart">
            <div class="chart-bars">
              <div 
                v-for="status in taskStatuses" 
                :key="status.type"
                class="chart-bar"
              >
                <div class="bar-label">{{ status.label }}</div>
                <div class="bar-container">
                  <div 
                    class="bar-fill" 
                    :style="{ width: status.percentage + '%' }"
                    :class="status.type"
                  ></div>
                </div>
                <div class="bar-value">{{ status.count }} ({{ status.percentage }}%)</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：最近活动和快速操作 -->
      <div class="right-column">
        <!-- 最近活动 -->
        <div class="recent-activities">
          <div class="section-header">
            <h3>最近活动</h3>
          </div>
          <div class="activities-list">
            <div 
              v-for="activity in recentActivities" 
              :key="activity.id" 
              class="activity-item"
            >
              <div class="activity-icon" :class="activity.type">
                {{ getActivityIcon(activity.type) }}
              </div>
              <div class="activity-content">
                <p class="activity-text">{{ activity.text }}</p>
                <span class="activity-time">{{ activity.time }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 即将到期的任务 -->
        <div class="upcoming-tasks">
          <div class="section-header">
            <h3>即将到期</h3>
            <span class="badge">{{ upcomingTasks.length }}</span>
          </div>
          <div class="tasks-list">
            <div 
              v-for="task in upcomingTasks" 
              :key="task.id" 
              class="task-item"
              :class="{ urgent: isTaskUrgent(task) }"
            >
              <div class="task-checkbox">
                <input 
                  type="checkbox" 
                  :checked="task.status === '已完成'"
                  @change="toggleTaskStatus(task)"
                >
              </div>
              <div class="task-info">
                <h4>{{ task.title }}</h4>
                <p class="task-project">{{ getProjectName(task.project_id) }}</p>
                <span class="task-deadline" :class="{ overdue: isOverdue(task) }">
                  {{ formatDate(task.due_date) }}
                </span>
              </div>
              <div class="task-priority" :class="task.priority">
                {{ task.priority }}
              </div>
            </div>
          </div>
        </div>

        <!-- 快速操作 -->
        <div class="quick-actions">
          <div class="section-header">
            <h3>快速操作</h3>
          </div>
          <div class="actions-grid">
            <button class="action-btn" @click="$router.push('/projects?create=true')">
              <span class="action-icon">➕</span>
              <span>新建项目</span>
            </button>
            <button class="action-btn" @click="$router.push('/tasks?create=true')">
              <span class="action-icon">📝</span>
              <span>创建任务</span>
            </button>
            <button class="action-btn" @click="exportData">
              <span class="action-icon">📤</span>
              <span>导出数据</span>
            </button>
            <button class="action-btn" @click="showStats = true">
              <span class="action-icon">📈</span>
              <span>查看报表</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay">
      <div class="loading-spinner"></div>
      <p>正在加载数据...</p>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Dashboard",
  data() {
    return {
      loading: true,
      projects: [],
      tasks: [],
      recentActivities: [],
      stats: {
        projects: {
          total: 0,
          completed: 0,
          in_progress: 0,
          planning: 0
        },
        tasks: {
          total: 0,
          completed: 0,
          in_progress: 0,
          pending: 0,
          overdue: 0
        }
      },
      currentDate: new Date().toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        weekday: 'long'
      })
    };
  },
  computed: {
    todayTasksCount() {
      return this.upcomingTasks.length;
    },
    completionRate() {
      const total = this.stats.tasks.total;
      return total > 0 ? Math.round((this.stats.tasks.completed / total) * 100) : 0;
    },
    inProgressRate() {
      const total = this.stats.tasks.total;
      return total > 0 ? Math.round((this.stats.tasks.in_progress / total) * 100) : 0;
    },
    todayDeadlines() {
      const today = new Date().toISOString().split('T')[0];
      return this.tasks.filter(task => task.due_date === today && task.status !== '已完成').length;
    },
    recentProjects() {
      return this.projects.slice(0, 5).sort((a, b) => b.progress - a.progress);
    },
    taskStatuses() {
      const total = this.stats.tasks.total;
      return [
        { type: "已完成", label: "已完成", count: this.stats.tasks.completed, percentage: total > 0 ? Math.round((this.stats.tasks.completed / total) * 100) : 0 },
        { type: "进行中", label: "进行中", count: this.stats.tasks.in_progress, percentage: total > 0 ? Math.round((this.stats.tasks.in_progress / total) * 100) : 0 },
        { type: "待处理", label: "待处理", count: this.stats.tasks.pending, percentage: total > 0 ? Math.round((this.stats.tasks.pending / total) * 100) : 0 },
        { type: "已延期", label: "已延期", count: this.stats.tasks.overdue, percentage: total > 0 ? Math.round((this.stats.tasks.overdue / total) * 100) : 0 }
      ];
    },
    upcomingTasks() {
      const today = new Date();
      const nextWeek = new Date(today.getTime() + 7 * 24 * 60 * 60 * 1000);
      
      return this.tasks
        .filter(task => {
          if (!task.due_date || task.status === '已完成') return false;
          const dueDate = new Date(task.due_date);
          return dueDate <= nextWeek;
        })
        .sort((a, b) => new Date(a.due_date) - new Date(b.due_date))
        .slice(0, 5);
    }
  },
  async mounted() {
    await this.fetchDashboardData();
  },
  methods: {
    async fetchDashboardData() {
      this.loading = true;
      try {
        // 并行获取项目列表和任务列表
        const [projectsResponse, tasksResponse] = await Promise.all([
          axios.get("http://localhost:5000/api/projects"),
          axios.get("http://localhost:5000/api/tasks")
        ]);

        this.projects = projectsResponse.data.data;
        this.tasks = tasksResponse.data.data;

        // 计算统计数据
        this.calculateStats();
        // 生成最近活动
        this.generateRecentActivities();

      } catch (error) {
        console.error("获取仪表板数据失败:", error);
      } finally {
        this.loading = false;
      }
    },

    calculateStats() {
      // 项目统计
      this.stats.projects.total = this.projects.length;
      this.stats.projects.completed = this.projects.filter(p => p.status === '已完成').length;
      this.stats.projects.in_progress = this.projects.filter(p => p.status === '进行中').length;
      this.stats.projects.planning = this.projects.filter(p => p.status === '规划中').length;

      // 任务统计
      this.stats.tasks.total = this.tasks.length;
      this.stats.tasks.completed = this.tasks.filter(t => t.status === '已完成').length;
      this.stats.tasks.in_progress = this.tasks.filter(t => t.status === '进行中').length;
      this.stats.tasks.pending = this.tasks.filter(t => t.status === '待处理').length;
      this.stats.tasks.overdue = this.tasks.filter(t => this.isOverdue(t)).length;
    },

    generateRecentActivities() {
      // 模拟最近活动数据
      this.recentActivities = [
        {
          id: 1,
          type: 'project',
          text: '新项目 "移动App开发" 已创建',
          time: '2小时前'
        },
        {
          id: 2,
          type: 'task',
          text: '任务 "UI组件开发" 状态更新为进行中',
          time: '4小时前'
        },
        {
          id: 3,
          type: 'task',
          text: '任务 "后端API设计" 已完成',
          time: '昨天'
        },
        {
          id: 4,
          type: 'project',
          text: '项目 "公司官网重构" 进度更新至 65%',
          time: '昨天'
        },
        {
          id: 5,
          type: 'task',
          text: '新任务 "用户测试" 已分配给张三',
          time: '2天前'
        }
      ];
    },

    getActivityIcon(type) {
      const icons = {
        project: '📁',
        task: '✅',
        user: '👤'
      };
      return icons[type] || '📢';
    },

    getProjectName(projectId) {
      const project = this.projects.find(p => p.id === projectId);
      return project ? project.name : `项目 #${projectId}`;
    },

    getProgressClass(progress) {
      if (progress < 30) return 'progress-low';
      if (progress < 70) return 'progress-medium';
      return 'progress-high';
    },

    isOverdue(task) {
      if (!task.due_date) return false;
      const dueDate = new Date(task.due_date);
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      return dueDate < today && task.status !== '已完成';
    },

    isTaskUrgent(task) {
      if (!task.due_date) return false;
      const dueDate = new Date(task.due_date);
      const today = new Date();
      const twoDaysLater = new Date(today.getTime() + 2 * 24 * 60 * 60 * 1000);
      return dueDate <= twoDaysLater && task.status !== '已完成';
    },

    formatDate(dateString) {
      if (!dateString) return '未设置';
      const date = new Date(dateString);
      return date.toLocaleDateString('zh-CN');
    },

    async toggleTaskStatus(task) {
      try {
        const newStatus = task.status === '已完成' ? '待处理' : '已完成';
        await axios.put(`http://localhost:5000/api/tasks/${task.id}`, {
          status: newStatus
        });
        
        // 更新本地数据
        task.status = newStatus;
        this.calculateStats();
        
      } catch (error) {
        console.error("更新任务状态失败:", error);
        alert("更新任务状态失败，请重试");
      }
    },

    exportData() {
      const data = {
        exportTime: new Date().toISOString(),
        projects: this.projects,
        tasks: this.tasks,
        stats: this.stats
      };
      
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `project-management-export-${new Date().toISOString().split('T')[0]}.json`;
      link.click();
      URL.revokeObjectURL(url);
    }
  }
};
</script>

<style scoped>
.dashboard {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
  min-height: 100vh;
}

/* 欢迎区域 */
.welcome-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 30px;
  color: white;
  margin-bottom: 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.welcome-content h1 {
  margin: 0 0 10px 0;
  font-size: 2.2rem;
  font-weight: 700;
}

.welcome-content p {
  margin: 0;
  opacity: 0.9;
  font-size: 1.1rem;
}

.quick-stats {
  display: flex;
  gap: 30px;
}

.stat-item {
  text-align: center;
}

.stat-label {
  display: block;
  font-size: 0.9rem;
  opacity: 0.8;
  margin-bottom: 5px;
}

.stat-value {
  display: block;
  font-size: 2rem;
  font-weight: bold;
}

/* 统计卡片网格 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 25px rgba(0, 0, 0, 0.12);
}

.stat-card.primary {
  border-left: 4px solid #3498db;
}

.stat-card.success {
  border-left: 4px solid #42b883;
}

.stat-card.warning {
  border-left: 4px solid #f39c12;
}

.stat-card.danger {
  border-left: 4px solid #e74c3c;
}

.stat-icon {
  font-size: 2.5rem;
}

.stat-content {
  flex: 1;
}

.stat-number {
  font-size: 2.2rem;
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-label {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.stat-trend {
  font-size: 0.8rem;
  padding: 4px 8px;
  border-radius: 12px;
  background: #f8f9fa;
  color: #7f8c8d;
}

/* 主要内容区域 */
.main-content {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 30px;
}

/* 左侧列样式 */
.left-column {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

/* 右侧列样式 */
.right-column {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

/* 区块通用样式 */
.chart-section,
.recent-activities,
.upcoming-tasks,
.quick-actions {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.3rem;
}

.btn-view-all {
  background: #42b883;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.3s;
}

.btn-view-all:hover {
  background: #369870;
}

.badge {
  background: #e74c3c;
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: bold;
}

/* 项目进度样式 */
.projects-progress {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.project-progress-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: background 0.3s;
}

.project-progress-item:hover {
  background: #e9ecef;
}

.project-info {
  flex: 1;
  min-width: 0;
}

.project-info h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.project-manager {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.progress-container {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  max-width: 200px;
}

.progress-bar {
  flex: 1;
  height: 8px;
  background: #ecf0f1;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.5s ease;
}

.progress-low {
  background: #e74c3c;
}

.progress-medium {
  background: #f39c12;
}

.progress-high {
  background: #42b883;
}

.progress-text {
  font-weight: bold;
  color: #2c3e50;
  min-width: 40px;
  text-align: right;
}

.project-status {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: bold;
  text-transform: uppercase;
}

.project-status.进行中 {
  background: #d4edda;
  color: #155724;
}

.project-status.规划中 {
  background: #fff3cd;
  color: #856404;
}

.project-status.已完成 {
  background: #d1ecf1;
  color: #0c5460;
}

/* 状态图表样式 */
.status-chart {
  margin-top: 10px;
}

.chart-bars {
  display: grid;
  gap: 15px;
}

.chart-bar {
  display: flex;
  align-items: center;
  gap: 15px;
}

.bar-label {
  min-width: 60px;
  color: #2c3e50;
  font-weight: 500;
}

.bar-container {
  flex: 1;
  height: 20px;
  background: #ecf0f1;
  border-radius: 10px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 10px;
  transition: width 0.5s ease;
}

.bar-fill.已完成 {
  background: #42b883;
}

.bar-fill.进行中 {
  background: #3498db;
}

.bar-fill.待处理 {
  background: #f39c12;
}

.bar-fill.已延期 {
  background: #e74c3c;
}

.bar-value {
  min-width: 80px;
  text-align: right;
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* 最近活动样式 */
.activities-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.activity-item {
  display: flex;
  align-items: flex-start;
  gap: 15px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: background 0.3s;
}

.activity-item:hover {
  background: #e9ecef;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  flex-shrink: 0;
}

.activity-icon.project {
  background: #e3f2fd;
  color: #1976d2;
}

.activity-icon.task {
  background: #e8f5e8;
  color: #2e7d32;
}

.activity-icon.user {
  background: #fff3e0;
  color: #f57c00;
}

.activity-content {
  flex: 1;
}

.activity-text {
  margin: 0 0 5px 0;
  color: #2c3e50;
  line-height: 1.4;
}

.activity-time {
  color: #7f8c8d;
  font-size: 0.8rem;
}

/* 即将到期任务样式 */
.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: all 0.3s;
  border-left: 3px solid transparent;
}

.task-item:hover {
  background: #e9ecef;
}

.task-item.urgent {
  border-left-color: #e74c3c;
  background: #fdedec;
}

.task-checkbox input {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.task-info {
  flex: 1;
  min-width: 0;
}

.task-info h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 0.95rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.task-project {
  color: #7f8c8d;
  font-size: 0.8rem;
  margin: 0 0 5px 0;
}

.task-deadline {
  font-size: 0.8rem;
  font-weight: 500;
}

.task-deadline.overdue {
  color: #e74c3c;
  font-weight: bold;
}

.task-priority {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 0.7rem;
  font-weight: bold;
  text-transform: uppercase;
}

.task-priority.高 {
  background: #f8d7da;
  color: #721c24;
}

.task-priority.中 {
  background: #fff3cd;
  color: #856404;
}

.task-priority.低 {
  background: #d1ecf1;
  color: #0c5460;
}

/* 快速操作样式 */
.actions-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 20px 10px;
  background: #f8f9fa;
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  color: #2c3e50;
}

.action-btn:hover {
  background: #e9ecef;
  border-color: #42b883;
  transform: translateY(-2px);
}

.action-icon {
  font-size: 1.5rem;
}

.action-btn span:last-child {
  font-size: 0.9rem;
  font-weight: 500;
}

/* 加载状态 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 5px solid #f3f3f3;
  border-top: 5px solid #42b883;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-overlay p {
  color: #7f8c8d;
  font-size: 1.1rem;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .main-content {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .dashboard {
    padding: 15px;
  }
  
  .welcome-section {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
  
  .quick-stats {
    justify-content: center;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .project-progress-item {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }
  
  .progress-container {
    max-width: none;
  }
  
  .actions-grid {
    grid-template-columns: 1fr;
  }
  
  .chart-bar {
    flex-direction: column;
    align-items: stretch;
    gap: 8px;
  }
  
  .bar-label {
    min-width: auto;
  }
  
  .bar-value {
    text-align: left;
  }
}
</style>