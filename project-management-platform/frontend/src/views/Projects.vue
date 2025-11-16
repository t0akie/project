<template>
  <div class="projects-page">
    <div class="page-header">
      <h1>项目列表</h1>
      <p>管理您的所有项目</p>
    </div>

    <!-- 数据统计图表 -->
    <div class="stats-section">
      <h2>项目统计概览</h2>
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-icon">📊</div>
          <div class="stat-content">
            <div class="stat-number">{{ projects.length }}</div>
            <div class="stat-label">总项目数</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">✅</div>
          <div class="stat-content">
            <div class="stat-number">{{ completedProjects }}</div>
            <div class="stat-label">已完成</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">🔄</div>
          <div class="stat-content">
            <div class="stat-number">{{ inProgressProjects }}</div>
            <div class="stat-label">进行中</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">📋</div>
          <div class="stat-content">
            <div class="stat-number">{{ planningProjects }}</div>
            <div class="stat-label">规划中</div>
          </div>
        </div>
      </div>
      
      <!-- 进度统计图表 -->
      <div class="progress-chart">
        <h3>项目进度分布</h3>
        <div class="chart-bars">
          <div 
            v-for="status in projectStatuses" 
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

    <!-- 搜索和筛选 -->
    <div class="search-filter-section">
      <div class="search-box">
        <input 
          v-model="searchQuery" 
          type="text" 
          placeholder="搜索项目名称或描述..." 
          @input="filterProjects"
        >
        <span class="search-icon">🔍</span>
      </div>
      
      <div class="filter-controls">
        <select v-model="statusFilter" @change="filterProjects">
          <option value="">全部状态</option>
          <option value="规划中">规划中</option>
          <option value="进行中">进行中</option>
          <option value="已完成">已完成</option>
          <option value="已暂停">已暂停</option>
        </select>
        
        <select v-model="progressFilter" @change="filterProjects">
          <option value="">全部进度</option>
          <option value="high">高进度 (75-100%)</option>
          <option value="medium">中进度 (25-74%)</option>
          <option value="low">低进度 (0-24%)</option>
        </select>
        
        <button @click="clearFilters" class="btn-clear">清除筛选</button>
      </div>
    </div>

    <!-- 操作栏 -->
    <div class="action-bar">
      <button @click="showCreateForm = true" class="btn-create">
        + 新建项目
      </button>
    </div>

    <!-- 创建项目表单 -->
    <div v-if="showCreateForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>创建新项目</h3>
          <button @click="closeCreateForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="createProject" class="project-form">
          <div class="form-group">
            <label>项目名称 *</label>
            <input 
              v-model="newProject.name" 
              type="text" 
              required 
              placeholder="输入项目名称"
            >
          </div>
          
          <div class="form-group">
            <label>项目描述</label>
            <textarea 
              v-model="newProject.description" 
              placeholder="描述项目目标和范围"
              rows="3"
            ></textarea>
          </div>
          
          <div class="form-group">
            <label>负责人</label>
            <input 
              v-model="newProject.manager" 
              type="text" 
              placeholder="项目负责人"
            >
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeCreateForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" :disabled="creating" class="btn-submit">
              {{ creating ? '创建中...' : '创建项目' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 编辑项目表单 -->
    <div v-if="showEditForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>编辑项目</h3>
          <button @click="closeEditForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="updateProject" class="project-form">
          <div class="form-group">
            <label>项目名称 *</label>
            <input 
              v-model="editingProject.name" 
              type="text" 
              required 
              placeholder="输入项目名称"
            >
          </div>
          
          <div class="form-group">
            <label>项目描述</label>
            <textarea 
              v-model="editingProject.description" 
              placeholder="描述项目目标和范围"
              rows="3"
            ></textarea>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>项目状态</label>
              <select v-model="editingProject.status">
                <option value="规划中">规划中</option>
                <option value="进行中">进行中</option>
                <option value="已完成">已完成</option>
                <option value="已暂停">已暂停</option>
              </select>
            </div>
            
            <div class="form-group">
              <label>负责人</label>
              <input 
                v-model="editingProject.manager" 
                type="text" 
                placeholder="项目负责人"
              >
            </div>
          </div>

          <div class="form-group">
            <label>完成进度</label>
            <div class="progress-input">
              <input 
                v-model.number="editingProject.progress" 
                type="range" 
                min="0" 
                max="100"
                class="progress-slider"
              >
              <span class="progress-value">{{ editingProject.progress }}%</span>
            </div>
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeEditForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" :disabled="updating" class="btn-submit">
              {{ updating ? '更新中...' : '更新项目' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      <p>正在加载项目数据...</p>
    </div>

    <!-- 错误状态 -->
    <div v-else-if="error" class="error">
      <p>加载失败: {{ error }}</p>
      <button @click="fetchProjects" class="retry-btn">重试</button>
    </div>

    <!-- 项目列表 -->
    <div v-else class="projects-container">
      <div class="list-header">
        <h3>项目列表 ({{ filteredProjects.length }})</h3>
        <div class="list-actions">
          <button @click="exportProjects" class="btn-export">导出数据</button>
        </div>
      </div>

      <div class="projects-grid">
        <div 
          v-for="project in filteredProjects" 
          :key="project.id" 
          class="project-card"
          :class="project.status"
        >
          <div class="project-header">
            <h3>{{ project.name }}</h3>
            <span class="project-status" :class="project.status">
              {{ project.status }}
            </span>
          </div>
          
          <p class="project-description">{{ project.description }}</p>
          
          <div class="project-progress">
            <div class="progress-bar">
              <div 
                class="progress-fill" 
                :style="{ width: project.progress + '%' }"
              ></div>
            </div>
            <span class="progress-text">{{ project.progress }}%</span>
          </div>

          <div class="project-meta">
            <div class="meta-item">
              <span class="meta-label">负责人:</span>
              <span class="meta-value">{{ project.manager }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">创建时间:</span>
              <span class="meta-value">{{ project.created_at }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">任务数量:</span>
              <span class="meta-value">{{ getProjectTaskCount(project.id) }}</span>
            </div>
          </div>

          <div class="project-actions">
            <button @click="viewProject(project)" class="btn-primary">查看详情</button>
            <button @click="editProject(project)" class="btn-secondary">编辑</button>
            <button @click="deleteProject(project.id)" class="btn-delete">删除</button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="filteredProjects.length === 0" class="empty-state">
        <p v-if="projects.length === 0">暂无项目数据</p>
        <p v-else>没有匹配搜索条件的项目</p>
        <button @click="showCreateForm = true" class="btn-primary">创建第一个项目</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Projects",
  data() {
    return {
      projects: [],
      filteredProjects: [],
      tasks: [],
      loading: true,
      error: null,
      showCreateForm: false,
      showEditForm: false,
      creating: false,
      updating: false,
      searchQuery: "",
      statusFilter: "",
      progressFilter: "",
      newProject: {
        name: "",
        description: "",
        manager: ""
      },
      editingProject: {
        id: null,
        name: "",
        description: "",
        status: "",
        progress: 0,
        manager: ""
      }
    };
  },
  computed: {
    completedProjects() {
      return this.projects.filter(p => p.status === "已完成").length;
    },
    inProgressProjects() {
      return this.projects.filter(p => p.status === "进行中").length;
    },
    planningProjects() {
      return this.projects.filter(p => p.status === "规划中").length;
    },
    pausedProjects() {
      return this.projects.filter(p => p.status === "已暂停").length;
    },
    projectStatuses() {
      const total = this.projects.length;
      return [
        { type: "已完成", label: "已完成", count: this.completedProjects, percentage: total > 0 ? Math.round((this.completedProjects / total) * 100) : 0 },
        { type: "进行中", label: "进行中", count: this.inProgressProjects, percentage: total > 0 ? Math.round((this.inProgressProjects / total) * 100) : 0 },
        { type: "规划中", label: "规划中", count: this.planningProjects, percentage: total > 0 ? Math.round((this.planningProjects / total) * 100) : 0 },
        { type: "已暂停", label: "已暂停", count: this.pausedProjects, percentage: total > 0 ? Math.round((this.pausedProjects / total) * 100) : 0 }
      ];
    }
  },
  async mounted() {
    await this.fetchProjects();
    await this.fetchTasks();
  },
  methods: {
    async fetchProjects() {
      this.loading = true;
      this.error = null;
      
      try {
        const response = await axios.get("http://localhost:5000/api/projects");
        this.projects = response.data.data;
        this.filteredProjects = this.projects;
      } catch (error) {
        console.error("获取项目列表失败:", error);
        this.error = "无法加载项目数据，请检查网络连接";
      } finally {
        this.loading = false;
      }
    },

    async fetchTasks() {
      try {
        const response = await axios.get("http://localhost:5000/api/tasks");
        this.tasks = response.data.data;
      } catch (error) {
        console.error("获取任务列表失败:", error);
      }
    },

    async createProject() {
      this.creating = true;
      
      try {
        if (!this.newProject.name.trim()) {
          alert("请输入项目名称");
          return;
        }

        const response = await axios.post(
          "http://localhost:5000/api/projects", 
          this.newProject
        );
        
        this.projects.push(response.data.data);
        this.filteredProjects = this.projects;
        this.closeCreateForm();
        alert("项目创建成功！");
        
      } catch (error) {
        console.error("创建项目失败:", error);
        alert("创建项目失败，请重试");
      } finally {
        this.creating = false;
      }
    },

    async updateProject() {
      this.updating = true;
      
      try {
        if (!this.editingProject.name.trim()) {
          alert("请输入项目名称");
          return;
        }

        const response = await axios.put(
          `http://localhost:5000/api/projects/${this.editingProject.id}`,
          this.editingProject
        );
        
        const index = this.projects.findIndex(p => p.id === this.editingProject.id);
        if (index !== -1) {
          this.projects[index] = response.data.data;
          this.filteredProjects = this.projects;
        }
        
        this.closeEditForm();
        alert("项目更新成功！");
        
      } catch (error) {
        console.error("更新项目失败:", error);
        alert("更新项目失败，请重试");
      } finally {
        this.updating = false;
      }
    },

    async deleteProject(projectId) {
      if (!confirm("确定要删除这个项目吗？此操作将同时删除项目下的所有任务，且不可恢复。")) {
        return;
      }

      try {
        await axios.delete(`http://localhost:5000/api/projects/${projectId}`);
        
        this.projects = this.projects.filter(project => project.id !== projectId);
        this.filteredProjects = this.filteredProjects.filter(project => project.id !== projectId);
        
        alert("项目删除成功！");
        
      } catch (error) {
        console.error("删除项目失败:", error);
        alert("删除项目失败，请重试");
      }
    },

    editProject(project) {
      this.editingProject = { ...project };
      this.showEditForm = true;
    },

    closeCreateForm() {
      this.showCreateForm = false;
      this.newProject = {
        name: "",
        description: "", 
        manager: ""
      };
    },

    closeEditForm() {
      this.showEditForm = false;
      this.editingProject = {
        id: null,
        name: "",
        description: "",
        status: "",
        progress: 0,
        manager: ""
      };
    },

    filterProjects() {
      let filtered = this.projects;

      // 搜索过滤
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase();
        filtered = filtered.filter(project => 
          project.name.toLowerCase().includes(query) ||
          project.description.toLowerCase().includes(query) ||
          project.manager.toLowerCase().includes(query)
        );
      }

      // 状态过滤
      if (this.statusFilter) {
        filtered = filtered.filter(project => project.status === this.statusFilter);
      }

      // 进度过滤
      if (this.progressFilter) {
        switch (this.progressFilter) {
          case 'high':
            filtered = filtered.filter(project => project.progress >= 75);
            break;
          case 'medium':
            filtered = filtered.filter(project => project.progress >= 25 && project.progress < 75);
            break;
          case 'low':
            filtered = filtered.filter(project => project.progress < 25);
            break;
        }
      }

      this.filteredProjects = filtered;
    },

    clearFilters() {
      this.searchQuery = "";
      this.statusFilter = "";
      this.progressFilter = "";
      this.filteredProjects = this.projects;
    },

    getProjectTaskCount(projectId) {
      return this.tasks.filter(task => task.project_id === projectId).length;
    },

    viewProject(project) {
      this.$router.push(`/projects/${project.id}`);
    },

    exportProjects() {
      const data = JSON.stringify(this.projects, null, 2);
      const blob = new Blob([data], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'projects-export.json';
      link.click();
      URL.revokeObjectURL(url);
      alert('项目数据已导出');
    }
  }
};
</script>

<style scoped>
.projects-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.page-header p {
  color: #7f8c8d;
  font-size: 1.1rem;
}

/* 统计区域样式 */
.stats-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
  margin-bottom: 30px;
}

.stats-section h2 {
  color: #2c3e50;
  margin-bottom: 25px;
  font-size: 1.5rem;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-icon {
  font-size: 2.5rem;
}

.stat-content {
  flex: 1;
}

.stat-number {
  font-size: 2rem;
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-label {
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* 进度图表样式 */
.progress-chart {
  margin-top: 30px;
}

.progress-chart h3 {
  color: #2c3e50;
  margin-bottom: 20px;
  font-size: 1.2rem;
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

.bar-fill.规划中 {
  background: #f39c12;
}

.bar-fill.已暂停 {
  background: #e74c3c;
}

.bar-value {
  min-width: 80px;
  text-align: right;
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* 搜索和筛选区域 */
.search-filter-section {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
  margin-bottom: 30px;
  display: flex;
  gap: 20px;
  align-items: flex-end;
}

.search-box {
  position: relative;
  flex: 1;
}

.search-box input {
  width: 100%;
  padding: 12px 45px 12px 15px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 1rem;
  box-sizing: border-box;
  transition: border-color 0.3s;
}

.search-box input:focus {
  outline: none;
  border-color: #42b883;
}

.search-icon {
  position: absolute;
  right: 15px;
  top: 50%;
  transform: translateY(-50%);
  color: #7f8c8d;
}

.filter-controls {
  display: flex;
  gap: 15px;
  align-items: center;
}

.filter-controls select {
  padding: 10px 15px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  background: white;
  font-size: 0.9rem;
}

.btn-clear {
  padding: 10px 20px;
  background: #95a5a6;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-clear:hover {
  background: #7f8c8d;
}

/* 操作栏样式 */
.action-bar {
  margin-bottom: 30px;
  text-align: right;
}

.btn-create {
  background: #42b883;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: background 0.3s;
}

.btn-create:hover {
  background: #369870;
}

/* 列表头部 */
.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.list-header h3 {
  color: #2c3e50;
  margin: 0;
}

.btn-export {
  padding: 8px 16px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-export:hover {
  background: #2980b9;
}

/* 模态框样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 25px;
  border-bottom: 1px solid #eee;
}

.modal-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.3rem;
}

.btn-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #7f8c8d;
}

.btn-close:hover {
  color: #2c3e50;
}

/* 表单样式 */
.project-form {
  padding: 25px;
}

.form-group {
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: bold;
  color: #2c3e50;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 1rem;
  box-sizing: border-box;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #42b883;
}

.progress-input {
  display: flex;
  align-items: center;
  gap: 15px;
}

.progress-slider {
  flex: 1;
}

.progress-value {
  min-width: 50px;
  text-align: center;
  font-weight: bold;
  color: #2c3e50;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 30px;
}

.btn-cancel {
  padding: 12px 24px;
  background: #ecf0f1;
  color: #2c3e50;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
}

.btn-cancel:hover {
  background: #dde4e6;
}

.btn-submit {
  padding: 12px 24px;
  background: #42b883;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
}

.btn-submit:hover:not(:disabled) {
  background: #369870;
}

.btn-submit:disabled {
  background: #7f8c8d;
  cursor: not-allowed;
}

/* 原有的其他样式保持不变 */
.loading, .error {
  text-align: center;
  padding: 40px;
  color: #7f8c8d;
}

.error {
  color: #e74c3c;
}

.retry-btn {
  margin-top: 10px;
  padding: 8px 16px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 25px;
}

.project-card {
  background: white;
  border-radius: 8px;
  padding: 25px;
  box-shadow: 0 2px 15px rgba(0,0,0,0.1);
  transition: transform 0.3s, box-shadow 0.3s;
}

.project-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 5px 20px rgba(0,0,0,0.15);
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.project-header h3 {
  color: #2c3e50;
  margin: 0;
  flex: 1;
}

.project-status {
  padding: 4px 12px;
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

.project-status.已暂停 {
  background: #e2e3e5;
  color: #383d41;
}

.project-description {
  color: #7f8c8d;
  line-height: 1.5;
  margin-bottom: 20px;
}

.project-progress {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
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
  background: #42b883;
  border-radius: 4px;
  transition: width 0.5s ease;
}

.progress-text {
  color: #2c3e50;
  font-weight: bold;
  min-width: 40px;
}

.project-meta {
  margin-bottom: 20px;
}

.meta-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 0.9rem;
}

.meta-label {
  color: #7f8c8d;
}

.meta-value {
  color: #2c3e50;
  font-weight: 500;
}

.project-actions {
  display: flex;
  gap: 10px;
}

.btn-primary, .btn-secondary, .btn-delete {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background-color 0.3s;
}

.btn-primary {
  background: #42b883;
  color: white;
}

.btn-primary:hover {
  background: #369870;
}

.btn-secondary {
  background: #ecf0f1;
  color: #2c3e50;
}

.btn-secondary:hover {
  background: #dde4e6;
}

.btn-delete {
  background: #e74c3c;
  color: white;
}

.btn-delete:hover {
  background: #c0392b;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #7f8c8d;
}

.empty-state p {
  margin-bottom: 20px;
  font-size: 1.1rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .search-filter-section {
    flex-direction: column;
    align-items: stretch;
  }
  
  .filter-controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .projects-grid {
    grid-template-columns: 1fr;
  }
  
  .project-actions {
    flex-direction: column;
  }
  
  .stats-cards {
    grid-template-columns: 1fr 1fr;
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