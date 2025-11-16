<template>
  <div class="tasks-page">
    <div class="page-header">
      <h1>任务管理</h1>
      <p>管理所有项目任务</p>
    </div>

    <!-- 数据统计图表 -->
    <div class="stats-section">
      <h2>任务统计概览</h2>
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-icon">📋</div>
          <div class="stat-content">
            <div class="stat-number">{{ tasks.length }}</div>
            <div class="stat-label">总任务数</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">✅</div>
          <div class="stat-content">
            <div class="stat-number">{{ completedTasks }}</div>
            <div class="stat-label">已完成</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">🔄</div>
          <div class="stat-content">
            <div class="stat-number">{{ inProgressTasks }}</div>
            <div class="stat-label">进行中</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">⏰</div>
          <div class="stat-content">
            <div class="stat-number">{{ overdueTasks }}</div>
            <div class="stat-label">已超期</div>
          </div>
        </div>
      </div>
      
      <!-- 状态统计图表 -->
      <div class="status-chart">
        <h3>任务状态分布</h3>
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

      <!-- 优先级统计 -->
      <div class="priority-stats">
        <h3>任务优先级分布</h3>
        <div class="priority-cards">
          <div class="priority-card high">
            <div class="priority-icon">🔥</div>
            <div class="priority-content">
              <div class="priority-count">{{ highPriorityTasks }}</div>
              <div class="priority-label">高优先级</div>
            </div>
          </div>
          <div class="priority-card medium">
            <div class="priority-icon">📝</div>
            <div class="priority-content">
              <div class="priority-count">{{ mediumPriorityTasks }}</div>
              <div class="priority-label">中优先级</div>
            </div>
          </div>
          <div class="priority-card low">
            <div class="priority-icon">💤</div>
            <div class="priority-content">
              <div class="priority-count">{{ lowPriorityTasks }}</div>
              <div class="priority-label">低优先级</div>
            </div>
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
          placeholder="搜索任务标题或描述..." 
          @input="filterTasks"
        >
        <span class="search-icon">🔍</span>
      </div>
      
      <div class="filter-controls">
        <select v-model="statusFilter" @change="filterTasks">
          <option value="">全部状态</option>
          <option value="待处理">待处理</option>
          <option value="进行中">进行中</option>
          <option value="已完成">已完成</option>
          <option value="已延期">已延期</option>
        </select>
        
        <select v-model="priorityFilter" @change="filterTasks">
          <option value="">全部优先级</option>
          <option value="高">高优先级</option>
          <option value="中">中优先级</option>
          <option value="低">低优先级</option>
        </select>

        <select v-model="projectFilter" @change="filterTasks">
          <option value="">全部项目</option>
          <option 
            v-for="project in projects" 
            :key="project.id" 
            :value="project.id"
          >
            {{ project.name }}
          </option>
        </select>
        
        <button @click="clearFilters" class="btn-clear">清除筛选</button>
      </div>
    </div>

    <!-- 操作栏 -->
    <div class="action-bar">
      <button @click="showCreateForm = true" class="btn-create">
        + 新建任务
      </button>
      <button @click="exportTasks" class="btn-export">导出数据</button>
    </div>

    <!-- 创建任务表单 -->
    <div v-if="showCreateForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>创建新任务</h3>
          <button @click="closeCreateForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="createTask" class="task-form">
          <div class="form-group">
            <label>任务标题 *</label>
            <input 
              v-model="newTask.title" 
              type="text" 
              required 
              placeholder="输入任务标题"
            >
          </div>
          
          <div class="form-group">
            <label>任务描述</label>
            <textarea 
              v-model="newTask.description" 
              placeholder="描述任务详情和要求"
              rows="3"
            ></textarea>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>关联项目 *</label>
              <select v-model="newTask.project_id" required>
                <option value="">选择项目</option>
                <option 
                  v-for="project in projects" 
                  :key="project.id" 
                  :value="project.id"
                >
                  {{ project.name }}
                </option>
              </select>
            </div>
            
            <div class="form-group">
              <label>负责人</label>
              <input 
                v-model="newTask.assignee" 
                type="text" 
                placeholder="任务负责人"
              >
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>优先级</label>
              <select v-model="newTask.priority">
                <option value="低">低</option>
                <option value="中" selected>中</option>
                <option value="高">高</option>
              </select>
            </div>
            
            <div class="form-group">
              <label>截止时间</label>
              <input 
                v-model="newTask.due_date" 
                type="date" 
                placeholder="选择截止日期"
              >
            </div>
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeCreateForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" :disabled="creating" class="btn-submit">
              {{ creating ? '创建中...' : '创建任务' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 编辑任务表单 -->
    <div v-if="showEditForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>编辑任务</h3>
          <button @click="closeEditForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="updateTask" class="task-form">
          <div class="form-group">
            <label>任务标题 *</label>
            <input 
              v-model="editingTask.title" 
              type="text" 
              required 
              placeholder="输入任务标题"
            >
          </div>
          
          <div class="form-group">
            <label>任务描述</label>
            <textarea 
              v-model="editingTask.description" 
              placeholder="描述任务详情和要求"
              rows="3"
            ></textarea>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>状态</label>
              <select v-model="editingTask.status">
                <option value="待处理">待处理</option>
                <option value="进行中">进行中</option>
                <option value="已完成">已完成</option>
                <option value="已延期">已延期</option>
              </select>
            </div>
            
            <div class="form-group">
              <label>负责人</label>
              <input 
                v-model="editingTask.assignee" 
                type="text" 
                placeholder="任务负责人"
              >
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>优先级</label>
              <select v-model="editingTask.priority">
                <option value="低">低</option>
                <option value="中">中</option>
                <option value="高">高</option>
              </select>
            </div>
            
            <div class="form-group">
              <label>截止时间</label>
              <input 
                v-model="editingTask.due_date" 
                type="date" 
                placeholder="选择截止日期"
              >
            </div>
          </div>

          <div class="form-group">
            <label>关联项目</label>
            <select v-model="editingTask.project_id">
              <option value="">选择项目</option>
              <option 
                v-for="project in projects" 
                :key="project.id" 
                :value="project.id"
              >
                {{ project.name }}
              </option>
            </select>
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeEditForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" :disabled="updating" class="btn-submit">
              {{ updating ? '更新中...' : '更新任务' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      <p>正在加载任务数据...</p>
    </div>

    <!-- 错误状态 -->
    <div v-else-if="error" class="error">
      <p>加载失败: {{ error }}</p>
      <button @click="fetchTasks" class="retry-btn">重试</button>
    </div>

    <!-- 任务管理界面 -->
    <div v-else class="tasks-container">
      <div class="list-header">
        <h3>任务列表 ({{ filteredTasks.length }})</h3>
        <div class="quick-actions">
          <button @click="bulkComplete" class="btn-bulk">批量完成</button>
          <button @click="showOverdueOnly" class="btn-overdue">只看超期</button>
        </div>
      </div>

      <!-- 任务列表 -->
      <div class="tasks-list">
        <div 
          v-for="task in filteredTasks" 
          :key="task.id" 
          class="task-card"
          :class="[task.status, { overdue: isOverdue(task), selected: selectedTasks.includes(task.id) }]"
        >
          <div class="task-checkbox">
            <input 
              type="checkbox" 
              :checked="selectedTasks.includes(task.id)"
              @change="toggleTaskSelection(task.id)"
            >
          </div>
          
          <div class="task-main">
            <div class="task-info">
              <h3 class="task-title">{{ task.title }}</h3>
              <p class="task-description">{{ task.description }}</p>
              <div class="task-meta">
                <span class="meta-item">
                  <span class="meta-label">负责人:</span>
                  <span class="meta-value">{{ task.assignee }}</span>
                </span>
                <span class="meta-item">
                  <span class="meta-label">所属项目:</span>
                  <span class="meta-value">{{ getProjectName(task.project_id) }}</span>
                </span>
                <span class="meta-item">
                  <span class="meta-label">截止时间:</span>
                  <span class="meta-value" :class="{ 'overdue-text': isOverdue(task) }">
                    {{ task.due_date || '未设置' }}
                  </span>
                </span>
              </div>
            </div>
            
            <div class="task-badges">
              <span class="priority-badge" :class="task.priority">
                {{ task.priority }}优先级
              </span>
              <span class="status-badge" :class="task.status">
                {{ task.status }}
              </span>
              <span v-if="isOverdue(task)" class="overdue-badge">已超期</span>
            </div>
          </div>

          <div class="task-actions">
            <div class="status-actions">
              <label>快速更新状态:</label>
              <select 
                :value="task.status" 
                @change="updateTaskStatus(task.id, $event.target.value)"
                class="status-select"
              >
                <option value="待处理">待处理</option>
                <option value="进行中">进行中</option>
                <option value="已完成">已完成</option>
                <option value="已延期">已延期</option>
              </select>
            </div>
            
            <div class="action-buttons">
              <button @click="editTask(task)" class="btn-edit">
                编辑
              </button>
              <button @click="deleteTask(task.id)" class="btn-delete">
                删除
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 批量操作栏 -->
      <div v-if="selectedTasks.length > 0" class="bulk-actions-bar">
        <span class="selected-count">已选择 {{ selectedTasks.length }} 个任务</span>
        <div class="bulk-buttons">
          <button @click="bulkUpdateStatus('进行中')" class="btn-bulk-action">标记为进行中</button>
          <button @click="bulkUpdateStatus('已完成')" class="btn-bulk-action">标记为已完成</button>
          <button @click="bulkDelete" class="btn-bulk-delete">批量删除</button>
          <button @click="clearSelection" class="btn-clear-selection">清除选择</button>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="filteredTasks.length === 0" class="empty-state">
        <p v-if="tasks.length === 0">暂无任务数据</p>
        <p v-else>没有匹配搜索条件的任务</p>
        <button @click="showCreateForm = true" class="btn-primary">创建第一个任务</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Tasks",
  data() {
    return {
      tasks: [],
      filteredTasks: [],
      projects: [],
      loading: true,
      error: null,
      searchQuery: "",
      statusFilter: "",
      priorityFilter: "",
      projectFilter: "",
      showCreateForm: false,
      showEditForm: false,
      creating: false,
      updating: false,
      selectedTasks: [],
      newTask: {
        title: "",
        description: "",
        project_id: "",
        assignee: "",
        priority: "中",
        due_date: ""
      },
      editingTask: {
        id: null,
        title: "",
        description: "",
        status: "",
        priority: "",
        assignee: "",
        project_id: "",
        due_date: ""
      }
    };
  },
  computed: {
    completedTasks() {
      return this.tasks.filter(t => t.status === "已完成").length;
    },
    inProgressTasks() {
      return this.tasks.filter(t => t.status === "进行中").length;
    },
    pendingTasks() {
      return this.tasks.filter(t => t.status === "待处理").length;
    },
    overdueTasks() {
      return this.tasks.filter(t => this.isOverdue(t)).length;
    },
    highPriorityTasks() {
      return this.tasks.filter(t => t.priority === "高").length;
    },
    mediumPriorityTasks() {
      return this.tasks.filter(t => t.priority === "中").length;
    },
    lowPriorityTasks() {
      return this.tasks.filter(t => t.priority === "低").length;
    },
    taskStatuses() {
      const total = this.tasks.length;
      return [
        { type: "已完成", label: "已完成", count: this.completedTasks, percentage: total > 0 ? Math.round((this.completedTasks / total) * 100) : 0 },
        { type: "进行中", label: "进行中", count: this.inProgressTasks, percentage: total > 0 ? Math.round((this.inProgressTasks / total) * 100) : 0 },
        { type: "待处理", label: "待处理", count: this.pendingTasks, percentage: total > 0 ? Math.round((this.pendingTasks / total) * 100) : 0 },
        { type: "已延期", label: "已延期", count: this.overdueTasks, percentage: total > 0 ? Math.round((this.overdueTasks / total) * 100) : 0 }
      ];
    }
  },
  async mounted() {
    await this.fetchProjects();
    await this.fetchTasks();
  },
  methods: {
    async fetchProjects() {
      try {
        const response = await axios.get("http://localhost:5000/api/projects");
        this.projects = response.data.data;
      } catch (error) {
        console.error("获取项目列表失败:", error);
      }
    },

    async fetchTasks() {
      this.loading = true;
      this.error = null;
      
      try {
        const response = await axios.get("http://localhost:5000/api/tasks");
        this.tasks = response.data.data;
        this.filteredTasks = [...this.tasks];
      } catch (error) {
        console.error("获取任务列表失败:", error);
        this.error = "无法加载任务数据，请检查网络连接";
      } finally {
        this.loading = false;
      }
    },

    async createTask() {
      this.creating = true;
      
      try {
        if (!this.newTask.title.trim()) {
          alert("请输入任务标题");
          return;
        }

        if (!this.newTask.project_id) {
          alert("请选择关联项目");
          return;
        }

        const response = await axios.post(
          "http://localhost:5000/api/tasks", 
          this.newTask
        );
        
        this.tasks.push(response.data.data);
        this.filteredTasks = [...this.tasks];
        this.closeCreateForm();
        alert("任务创建成功！");
        
      } catch (error) {
        console.error("创建任务失败:", error);
        alert("创建任务失败，请重试");
      } finally {
        this.creating = false;
      }
    },

    async updateTask() {
      this.updating = true;
      
      try {
        if (!this.editingTask.title.trim()) {
          alert("请输入任务标题");
          return;
        }

        const response = await axios.put(
          `http://localhost:5000/api/tasks/${this.editingTask.id}`,
          this.editingTask
        );

        const taskIndex = this.tasks.findIndex(task => task.id === this.editingTask.id);
        if (taskIndex !== -1) {
          this.tasks[taskIndex] = response.data.data;
          this.filteredTasks = [...this.tasks];
        }

        this.closeEditForm();
        alert("任务更新成功！");
        
      } catch (error) {
        console.error("更新任务失败:", error);
        alert("更新任务失败，请重试");
      } finally {
        this.updating = false;
      }
    },

    async deleteTask(taskId) {
      if (!confirm("确定要删除这个任务吗？此操作不可恢复。")) {
        return;
      }

      try {
        await axios.delete(`http://localhost:5000/api/tasks/${taskId}`);
        
        this.tasks = this.tasks.filter(task => task.id !== taskId);
        this.filteredTasks = this.filteredTasks.filter(task => task.id !== taskId);
        this.selectedTasks = this.selectedTasks.filter(id => id !== taskId);
        
        alert("任务删除成功！");
        
      } catch (error) {
        console.error("删除任务失败:", error);
        alert("删除任务失败，请重试");
      }
    },

    async bulkDelete() {
      if (!confirm(`确定要删除选中的 ${this.selectedTasks.length} 个任务吗？此操作不可恢复。`)) {
        return;
      }

      try {
        // 批量删除选中的任务
        for (const taskId of this.selectedTasks) {
          await axios.delete(`http://localhost:5000/api/tasks/${taskId}`);
        }
        
        // 更新本地数据
        this.tasks = this.tasks.filter(task => !this.selectedTasks.includes(task.id));
        this.filteredTasks = this.filteredTasks.filter(task => !this.selectedTasks.includes(task.id));
        this.selectedTasks = [];
        
        alert("批量删除成功！");
        
      } catch (error) {
        console.error("批量删除失败:", error);
        alert("批量删除失败，请重试");
      }
    },

    editTask(task) {
      this.editingTask = { ...task };
      this.showEditForm = true;
    },

    closeCreateForm() {
      this.showCreateForm = false;
      this.newTask = {
        title: "",
        description: "",
        project_id: "",
        assignee: "",
        priority: "中",
        due_date: ""
      };
    },

    closeEditForm() {
      this.showEditForm = false;
      this.editingTask = {
        id: null,
        title: "",
        description: "",
        status: "",
        priority: "",
        assignee: "",
        project_id: "",
        due_date: ""
      };
    },

    filterTasks() {
      let filtered = this.tasks;

      // 搜索过滤
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase();
        filtered = filtered.filter(task => 
          task.title.toLowerCase().includes(query) ||
          task.description.toLowerCase().includes(query) ||
          task.assignee.toLowerCase().includes(query)
        );
      }

      // 状态过滤
      if (this.statusFilter) {
        filtered = filtered.filter(task => task.status === this.statusFilter);
      }

      // 优先级过滤
      if (this.priorityFilter) {
        filtered = filtered.filter(task => task.priority === this.priorityFilter);
      }

      // 项目过滤
      if (this.projectFilter) {
        filtered = filtered.filter(task => task.project_id == this.projectFilter);
      }

      this.filteredTasks = filtered;
    },

    clearFilters() {
      this.searchQuery = "";
      this.statusFilter = "";
      this.priorityFilter = "";
      this.projectFilter = "";
      this.filteredTasks = [...this.tasks];
    },

    async updateTaskStatus(taskId, newStatus) {
      try {
        const response = await axios.put(
          `http://localhost:5000/api/tasks/${taskId}`,
          { status: newStatus }
        );

        const taskIndex = this.tasks.findIndex(task => task.id === taskId);
        if (taskIndex !== -1) {
          this.tasks[taskIndex].status = newStatus;
          this.filterTasks();
        }
      } catch (error) {
        console.error("更新任务状态失败:", error);
        alert("更新任务状态失败，请重试");
      }
    },

    async bulkUpdateStatus(newStatus) {
      try {
        for (const taskId of this.selectedTasks) {
          await axios.put(
            `http://localhost:5000/api/tasks/${taskId}`,
            { status: newStatus }
          );
          
          const taskIndex = this.tasks.findIndex(task => task.id === taskId);
          if (taskIndex !== -1) {
            this.tasks[taskIndex].status = newStatus;
          }
        }
        
        this.filterTasks();
        this.selectedTasks = [];
        alert(`已成功将 ${this.selectedTasks.length} 个任务标记为 ${newStatus}`);
        
      } catch (error) {
        console.error("批量更新状态失败:", error);
        alert("批量更新状态失败，请重试");
      }
    },

    toggleTaskSelection(taskId) {
      const index = this.selectedTasks.indexOf(taskId);
      if (index > -1) {
        this.selectedTasks.splice(index, 1);
      } else {
        this.selectedTasks.push(taskId);
      }
    },

    clearSelection() {
      this.selectedTasks = [];
    },

    bulkComplete() {
      if (this.selectedTasks.length === 0) {
        alert("请先选择要完成的任务");
        return;
      }
      this.bulkUpdateStatus("已完成");
    },

    showOverdueOnly() {
      this.statusFilter = "";
      this.priorityFilter = "";
      this.projectFilter = "";
      this.searchQuery = "";
      this.filteredTasks = this.tasks.filter(task => this.isOverdue(task));
    },

    getProjectName(projectId) {
      const project = this.projects.find(p => p.id === projectId);
      return project ? project.name : `项目 #${projectId}`;
    },

    isOverdue(task) {
      if (!task.due_date) return false;
      
      const dueDate = new Date(task.due_date);
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      
      return dueDate < today && task.status !== "已完成";
    },

    exportTasks() {
      const data = JSON.stringify(this.tasks, null, 2);
      const blob = new Blob([data], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'tasks-export.json';
      link.click();
      URL.revokeObjectURL(url);
      alert('任务数据已导出');
    }
  }
};
</script>

<style scoped>
.tasks-page {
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

/* 状态图表样式 */
.status-chart {
  margin-bottom: 30px;
}

.status-chart h3 {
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

/* 优先级统计 */
.priority-stats h3 {
  color: #2c3e50;
  margin-bottom: 20px;
  font-size: 1.2rem;
}

.priority-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
}

.priority-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  border-radius: 8px;
  color: white;
}

.priority-card.high {
  background: linear-gradient(135deg, #e74c3c, #c0392b);
}

.priority-card.medium {
  background: linear-gradient(135deg, #f39c12, #e67e22);
}

.priority-card.low {
  background: linear-gradient(135deg, #3498db, #2980b9);
}

.priority-icon {
  font-size: 2rem;
}

.priority-content {
  flex: 1;
}

.priority-count {
  font-size: 1.5rem;
  font-weight: bold;
  margin-bottom: 5px;
}

.priority-label {
  font-size: 0.9rem;
  opacity: 0.9;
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
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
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

.btn-export {
  background: #3498db;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
}

.btn-export:hover {
  background: #2980b9;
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

.quick-actions {
  display: flex;
  gap: 10px;
}

.btn-bulk, .btn-overdue {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-bulk {
  background: #2ecc71;
  color: white;
}

.btn-bulk:hover {
  background: #27ae60;
}

.btn-overdue {
  background: #e74c3c;
  color: white;
}

.btn-overdue:hover {
  background: #c0392b;
}

/* 任务列表 */
.tasks-list {
  display: grid;
  gap: 15px;
  margin-bottom: 20px;
}

.task-card {
  display: flex;
  align-items: flex-start;
  gap: 15px;
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  transition: transform 0.3s, box-shadow 0.3s;
  border-left: 4px solid transparent;
}

.task-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.15);
}

.task-card.overdue {
  border-left-color: #e74c3c;
}

.task-card.selected {
  background: #f8f9fa;
  border: 2px solid #3498db;
}

.task-checkbox {
  margin-top: 5px;
}

.task-checkbox input {
  width: 18px;
  height: 18px;
}

.task-main {
  display: flex;
  flex: 1;
  gap: 20px;
  align-items: flex-start;
}

.task-info {
  flex: 1;
}

.task-title {
  color: #2c3e50;
  margin: 0 0 8px 0;
  font-size: 1.2rem;
}

.task-description {
  color: #7f8c8d;
  line-height: 1.5;
  margin-bottom: 15px;
}

.task-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.meta-item {
  display: flex;
  gap: 10px;
  font-size: 0.9rem;
}

.meta-label {
  color: #7f8c8d;
  min-width: 70px;
}

.meta-value {
  color: #2c3e50;
  font-weight: 500;
}

.overdue-text {
  color: #e74c3c;
  font-weight: bold;
}

.task-badges {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 120px;
}

.priority-badge, .status-badge, .overdue-badge {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: bold;
  text-transform: uppercase;
  text-align: center;
}

.priority-badge.高 {
  background: #f8d7da;
  color: #721c24;
}

.priority-badge.中 {
  background: #fff3cd;
  color: #856404;
}

.priority-badge.低 {
  background: #d1ecf1;
  color: #0c5460;
}

.status-badge.待处理 {
  background: #e2e3e5;
  color: #383d41;
}

.status-badge.进行中 {
  background: #d1ecf1;
  color: #0c5460;
}

.status-badge.已完成 {
  background: #d4edda;
  color: #155724;
}

.status-badge.已延期 {
  background: #f8d7da;
  color: #721c24;
}

.overdue-badge {
  background: #e74c3c;
  color: white;
}

.task-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 15px;
  padding-top: 20px;
  border-top: 1px solid #ecf0f1;
  width: 100%;
}

.status-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-actions label {
  font-weight: bold;
  color: #2c3e50;
  font-size: 0.9rem;
}

.status-select {
  padding: 6px 10px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.btn-edit, .btn-delete {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background-color 0.3s;
}

.btn-edit {
  background: #3498db;
  color: white;
}

.btn-edit:hover {
  background: #2980b9;
}

.btn-delete {
  background: #e74c3c;
  color: white;
}

.btn-delete:hover {
  background: #c0392b;
}

/* 批量操作栏 */
.bulk-actions-bar {
  background: #3498db;
  color: white;
  padding: 15px 20px;
  border-radius: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.selected-count {
  font-weight: bold;
}

.bulk-buttons {
  display: flex;
  gap: 10px;
}

.btn-bulk-action, .btn-bulk-delete, .btn-clear-selection {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-bulk-action {
  background: #2ecc71;
  color: white;
}

.btn-bulk-action:hover {
  background: #27ae60;
}

.btn-bulk-delete {
  background: #e74c3c;
  color: white;
}

.btn-bulk-delete:hover {
  background: #c0392b;
}

.btn-clear-selection {
  background: #95a5a6;
  color: white;
}

.btn-clear-selection:hover {
  background: #7f8c8d;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #7f8c8d;
}

.empty-state p {
  margin-bottom: 20px;
  font-size: 1.1rem;
}

.btn-primary {
  background: #42b883;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary:hover {
  background: #369870;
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
  max-width: 600px;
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
.task-form {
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

/* 加载和错误状态 */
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
  
  .action-bar {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .list-header {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .quick-actions {
    justify-content: stretch;
  }
  
  .task-card {
    flex-direction: column;
  }
  
  .task-main {
    flex-direction: column;
    gap: 15px;
  }
  
  .task-badges {
    flex-direction: row;
    min-width: auto;
    width: 100%;
    justify-content: flex-start;
  }
  
  .task-actions {
    flex-direction: column;
    align-items: stretch;
  }
  
  .status-actions {
    justify-content: space-between;
  }
  
  .bulk-actions-bar {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .bulk-buttons {
    flex-direction: column;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .stats-cards, .priority-cards {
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