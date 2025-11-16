<template>
  <div class="project-detail-page">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      <div class="loading-spinner"></div>
      <p>正在加载项目信息...</p>
    </div>

    <!-- 错误状态 -->
    <div v-else-if="error" class="error">
      <p>{{ error }}</p>
      <button @click="$router.back()" class="btn-secondary">返回</button>
    </div>

    <!-- 项目详情内容 -->
    <div v-else-if="project" class="project-detail">
      <!-- 页面头部 -->
      <div class="page-header">
        <button @click="$router.back()" class="back-btn">
          ← 返回项目列表
        </button>
        <div class="header-content">
          <div class="project-title-section">
            <h1>{{ project.name }}</h1>
            <span class="project-status" :class="project.status">
              {{ project.status }}
            </span>
          </div>
          <div class="header-actions">
            <button @click="showEditForm = true" class="btn-edit">
              编辑项目
            </button>
            <button @click="showCreateTaskForm = true" class="btn-primary">
              + 添加任务
            </button>
            <button @click="exportProjectData" class="btn-export">
              导出数据
            </button>
          </div>
        </div>
        <p class="project-description">{{ project.description }}</p>
      </div>

      <!-- 标签页导航 -->
      <div class="tab-navigation">
        <button 
          v-for="tab in tabs" 
          :key="tab.id"
          :class="['tab-btn', { active: activeTab === tab.id }]"
          @click="activeTab = tab.id"
        >
          <span class="tab-icon">{{ tab.icon }}</span>
          {{ tab.name }}
          <span v-if="tab.badge" class="tab-badge">{{ tab.badge }}</span>
        </button>
      </div>

      <!-- 概览标签页 -->
      <div v-if="activeTab === 'overview'" class="tab-content">
        <!-- 项目概览 -->
        <div class="project-overview">
          <div class="overview-cards">
            <div class="overview-card">
              <div class="card-icon">📊</div>
              <div class="card-content">
                <div class="card-value">{{ project.progress }}%</div>
                <div class="card-label">完成进度</div>
              </div>
            </div>
            
            <div class="overview-card">
              <div class="card-icon">👤</div>
              <div class="card-content">
                <div class="card-value">{{ project.manager }}</div>
                <div class="card-label">项目负责人</div>
              </div>
            </div>
            
            <div class="overview-card">
              <div class="card-icon">📅</div>
              <div class="card-content">
                <div class="card-value">{{ project.created_at }}</div>
                <div class="card-label">创建时间</div>
              </div>
            </div>
            
            <div class="overview-card">
              <div class="card-icon">📝</div>
              <div class="card-content">
                <div class="card-value">{{ projectTasks.length }}</div>
                <div class="card-label">总任务数</div>
              </div>
            </div>
          </div>

          <!-- 进度条 -->
          <div class="progress-section">
            <div class="progress-header">
              <h3>项目进度</h3>
              <span>{{ project.progress }}%</span>
            </div>
            <div class="progress-bar">
              <div 
                class="progress-fill" 
                :style="{ width: project.progress + '%' }"
                :class="progressColor"
              ></div>
            </div>
          </div>
        </div>

        <!-- 项目任务 -->
        <div class="project-tasks">
          <div class="tasks-header">
            <h2>项目任务 ({{ filteredTasks.length }})</h2>
            <div class="tasks-filter">
              <select v-model="taskStatusFilter" class="filter-select">
                <option value="">全部状态</option>
                <option value="待处理">待处理</option>
                <option value="进行中">进行中</option>
                <option value="已完成">已完成</option>
                <option value="已延期">已延期</option>
              </select>
              <select v-model="taskPriorityFilter" class="filter-select">
                <option value="">全部优先级</option>
                <option value="高">高优先级</option>
                <option value="中">中优先级</option>
                <option value="低">低优先级</option>
              </select>
            </div>
          </div>

          <!-- 任务统计 -->
          <div class="tasks-stats">
            <div class="task-stat">
              <span class="stat-count">{{ totalTasks }}</span>
              <span class="stat-label">总任务</span>
            </div>
            <div class="task-stat">
              <span class="stat-count">{{ completedTasks }}</span>
              <span class="stat-label">已完成</span>
            </div>
            <div class="task-stat">
              <span class="stat-count">{{ inProgressTasks }}</span>
              <span class="stat-label">进行中</span>
            </div>
            <div class="task-stat">
              <span class="stat-count">{{ pendingTasks }}</span>
              <span class="stat-label">待处理</span>
            </div>
          </div>

          <!-- 任务列表 -->
          <div class="tasks-list">
            <div 
              v-for="task in filteredTasks" 
              :key="task.id" 
              class="task-card"
              :class="[task.status, { overdue: isOverdue(task) }]"
            >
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
                
                <button @click="editTask(task)" class="btn-edit-small">
                  编辑
                </button>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="filteredTasks.length === 0" class="empty-tasks">
            <div class="empty-icon">📝</div>
            <p>该项目暂无任务</p>
            <button @click="showCreateTaskForm = true" class="btn-primary">
              添加第一个任务
            </button>
          </div>
        </div>
      </div>

      <!-- 时间线/里程碑标签页 -->
      <div v-if="activeTab === 'timeline'" class="tab-content">
        <div class="timeline-section">
          <div class="section-header">
            <h2>项目时间线</h2>
            <button @click="showCreateMilestoneForm = true" class="btn-primary">
              + 添加里程碑
            </button>
          </div>
          
          <div class="timeline-container">
            <div class="timeline">
              <div 
                v-for="milestone in milestones" 
                :key="milestone.id" 
                class="milestone-item"
                :class="{ completed: milestone.completed }"
              >
                <div class="milestone-marker">
                  <div class="marker-dot"></div>
                  <div class="marker-line"></div>
                </div>
                <div class="milestone-content">
                  <div class="milestone-header">
                    <h3>{{ milestone.title }}</h3>
                    <span class="milestone-date">{{ milestone.due_date }}</span>
                  </div>
                  <p class="milestone-description">{{ milestone.description }}</p>
                  <div class="milestone-progress">
                    <div class="progress-bar">
                      <div 
                        class="progress-fill" 
                        :style="{ width: milestone.progress + '%' }"
                      ></div>
                    </div>
                    <span class="progress-text">{{ milestone.progress }}%</span>
                  </div>
                  <div class="milestone-actions">
                    <button 
                      @click="toggleMilestoneStatus(milestone)" 
                      class="btn-status"
                      :class="milestone.completed ? 'completed' : 'pending'"
                    >
                      {{ milestone.completed ? '标记为未完成' : '标记为完成' }}
                    </button>
                    <button @click="editMilestone(milestone)" class="btn-edit">
                      编辑
                    </button>
                    <button @click="deleteMilestone(milestone.id)" class="btn-delete">
                      删除
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="milestones.length === 0" class="empty-state">
            <div class="empty-icon">🎯</div>
            <p>暂无里程碑</p>
            <button @click="showCreateMilestoneForm = true" class="btn-primary">
              添加第一个里程碑
            </button>
          </div>
        </div>
      </div>

      <!-- 文档管理标签页 -->
      <div v-if="activeTab === 'documents'" class="tab-content">
        <div class="documents-section">
          <div class="section-header">
            <h2>项目文档</h2>
            <button @click="showUploadDocumentForm = true" class="btn-primary">
              + 上传文档
            </button>
          </div>

          <div class="documents-grid">
            <div 
              v-for="document in documents" 
              :key="document.id" 
              class="document-card"
            >
              <div class="document-icon">
                {{ getDocumentIcon(document.type) }}
              </div>
              <div class="document-info">
                <h3>{{ document.name }}</h3>
                <p class="document-meta">
                  {{ document.size }} • {{ document.uploaded_by }} • {{ document.upload_date }}
                </p>
              </div>
              <div class="document-actions">
                <button @click="downloadDocument(document)" class="btn-download">
                  下载
                </button>
                <button @click="deleteDocument(document.id)" class="btn-delete">
                  删除
                </button>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="documents.length === 0" class="empty-state">
            <div class="empty-icon">📄</div>
            <p>暂无文档</p>
            <button @click="showUploadDocumentForm = true" class="btn-primary">
              上传第一个文档
            </button>
          </div>
        </div>
      </div>

      <!-- 团队成员标签页 -->
      <div v-if="activeTab === 'team'" class="tab-content">
        <div class="team-section">
          <div class="section-header">
            <h2>项目团队</h2>
            <button @click="showAddMemberForm = true" class="btn-primary">
              + 添加成员
            </button>
          </div>

          <div class="team-grid">
            <div 
              v-for="member in teamMembers" 
              :key="member.id" 
              class="team-member-card"
            >
              <div class="member-avatar">
                {{ getInitials(member.name) }}
              </div>
              <div class="member-info">
                <h3>{{ member.name }}</h3>
                <p class="member-role">{{ member.role }}</p>
                <p class="member-email">{{ member.email }}</p>
              </div>
              <div class="member-stats">
                <div class="stat">
                  <span class="stat-number">{{ member.taskCount }}</span>
                  <span class="stat-label">任务</span>
                </div>
                <div class="stat">
                  <span class="stat-number">{{ member.completedTasks }}</span>
                  <span class="stat-label">已完成</span>
                </div>
              </div>
              <div class="member-actions">
                <button @click="editMemberRole(member)" class="btn-edit">
                  编辑角色
                </button>
                <button @click="removeMember(member.id)" class="btn-delete">
                  移除
                </button>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="teamMembers.length === 0" class="empty-state">
            <div class="empty-icon">👥</div>
            <p>暂无团队成员</p>
            <button @click="showAddMemberForm = true" class="btn-primary">
              添加第一个成员
            </button>
          </div>
        </div>
      </div>

      <!-- 讨论区标签页 -->
      <div v-if="activeTab === 'discussions'" class="tab-content">
        <div class="discussions-section">
          <div class="section-header">
            <h2>项目讨论</h2>
            <button @click="showCreateDiscussionForm = true" class="btn-primary">
              + 新建讨论
            </button>
          </div>

          <div class="discussions-list">
            <div 
              v-for="discussion in discussions" 
              :key="discussion.id" 
              class="discussion-card"
            >
              <div class="discussion-header">
                <div class="discussion-author">
                  <div class="author-avatar">
                    {{ getInitials(discussion.author) }}
                  </div>
                  <div class="author-info">
                    <h3>{{ discussion.author }}</h3>
                    <span class="discussion-date">{{ discussion.created_at }}</span>
                  </div>
                </div>
                <div class="discussion-actions">
                  <button @click="editDiscussion(discussion)" class="btn-edit">
                    编辑
                  </button>
                  <button @click="deleteDiscussion(discussion.id)" class="btn-delete">
                    删除
                  </button>
                </div>
              </div>
              <div class="discussion-content">
                <h4>{{ discussion.title }}</h4>
                <p>{{ discussion.content }}</p>
              </div>
              <div class="discussion-footer">
                <button @click="toggleLike(discussion)" class="btn-like">
                  👍 {{ discussion.likes }}
                </button>
                <button @click="showComments(discussion)" class="btn-comments">
                  💬 {{ discussion.comments.length }} 条回复
                </button>
              </div>

              <!-- 评论区域 -->
              <div v-if="discussion.showComments" class="comments-section">
                <div 
                  v-for="comment in discussion.comments" 
                  :key="comment.id" 
                  class="comment-item"
                >
                  <div class="comment-author">
                    <div class="author-avatar small">
                      {{ getInitials(comment.author) }}
                    </div>
                    <div class="comment-content">
                      <strong>{{ comment.author }}</strong>
                      <p>{{ comment.content }}</p>
                      <span class="comment-date">{{ comment.created_at }}</span>
                    </div>
                  </div>
                </div>
                <div class="add-comment">
                  <textarea 
                    v-model="newComment" 
                    placeholder="写下你的回复..."
                    rows="2"
                  ></textarea>
                  <button @click="addComment(discussion)" class="btn-primary">
                    发表回复
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="discussions.length === 0" class="empty-state">
            <div class="empty-icon">💬</div>
            <p>暂无讨论</p>
            <button @click="showCreateDiscussionForm = true" class="btn-primary">
              开始第一个讨论
            </button>
          </div>
        </div>
      </div>

      <!-- 设置标签页 -->
      <div v-if="activeTab === 'settings'" class="tab-content">
        <div class="settings-section">
          <div class="section-header">
            <h2>项目设置</h2>
          </div>

          <div class="settings-grid">
            <!-- 基本信息设置 -->
            <div class="settings-card">
              <h3>基本信息</h3>
              <div class="setting-item">
                <label>项目名称</label>
                <input 
                  v-model="projectSettings.name" 
                  type="text" 
                  placeholder="项目名称"
                >
              </div>
              <div class="setting-item">
                <label>项目描述</label>
                <textarea 
                  v-model="projectSettings.description" 
                  placeholder="项目描述"
                  rows="3"
                ></textarea>
              </div>
              <div class="setting-item">
                <label>项目负责人</label>
                <input 
                  v-model="projectSettings.manager" 
                  type="text" 
                  placeholder="负责人"
                >
              </div>
            </div>

            <!-- 进度设置 -->
            <div class="settings-card">
              <h3>进度设置</h3>
              <div class="setting-item">
                <label>项目状态</label>
                <select v-model="projectSettings.status">
                  <option value="规划中">规划中</option>
                  <option value="进行中">进行中</option>
                  <option value="已完成">已完成</option>
                  <option value="已暂停">已暂停</option>
                </select>
              </div>
              <div class="setting-item">
                <label>完成进度</label>
                <div class="progress-input">
                  <input 
                    v-model.number="projectSettings.progress" 
                    type="range" 
                    min="0" 
                    max="100"
                    class="progress-slider"
                  >
                  <span class="progress-value">{{ projectSettings.progress }}%</span>
                </div>
              </div>
            </div>

            <!-- 危险操作 -->
            <div class="settings-card danger-zone">
              <h3>危险操作</h3>
              <div class="setting-item">
                <p>删除项目将同时删除所有相关任务和数据，此操作不可恢复。</p>
                <button @click="confirmDeleteProject" class="btn-danger">
                  删除项目
                </button>
              </div>
            </div>
          </div>

          <div class="settings-actions">
            <button @click="resetSettings" class="btn-secondary">
              重置
            </button>
            <button @click="saveSettings" class="btn-primary">
              保存设置
            </button>
          </div>
        </div>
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

    <!-- 创建任务表单 -->
    <div v-if="showCreateTaskForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>为 "{{ project.name }}" 创建任务</h3>
          <button @click="closeCreateTaskForm" class="btn-close">&times;</button>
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
              <label>负责人</label>
              <input 
                v-model="newTask.assignee" 
                type="text" 
                placeholder="任务负责人"
              >
            </div>
            
            <div class="form-group">
              <label>优先级</label>
              <select v-model="newTask.priority">
                <option value="低">低</option>
                <option value="中" selected>中</option>
                <option value="高">高</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label>截止时间</label>
            <input 
              v-model="newTask.due_date" 
              type="date" 
              placeholder="选择截止日期"
            >
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeCreateTaskForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" :disabled="creatingTask" class="btn-submit">
              {{ creatingTask ? '创建中...' : '创建任务' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 创建里程碑表单 -->
    <div v-if="showCreateMilestoneForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>创建里程碑</h3>
          <button @click="closeCreateMilestoneForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="createMilestone" class="milestone-form">
          <div class="form-group">
            <label>里程碑标题 *</label>
            <input 
              v-model="newMilestone.title" 
              type="text" 
              required 
              placeholder="输入里程碑标题"
            >
          </div>
          
          <div class="form-group">
            <label>描述</label>
            <textarea 
              v-model="newMilestone.description" 
              placeholder="描述里程碑内容"
              rows="3"
            ></textarea>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>截止日期</label>
              <input 
                v-model="newMilestone.due_date" 
                type="date" 
                required
              >
            </div>
            
            <div class="form-group">
              <label>进度</label>
              <div class="progress-input">
                <input 
                  v-model.number="newMilestone.progress" 
                  type="range" 
                  min="0" 
                  max="100"
                  class="progress-slider"
                >
                <span class="progress-value">{{ newMilestone.progress }}%</span>
              </div>
            </div>
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeCreateMilestoneForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" class="btn-submit">
              创建里程碑
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 上传文档表单 -->
    <div v-if="showUploadDocumentForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>上传文档</h3>
          <button @click="closeUploadDocumentForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="uploadDocument" class="document-form">
          <div class="form-group">
            <label>文档名称 *</label>
            <input 
              v-model="newDocument.name" 
              type="text" 
              required 
              placeholder="输入文档名称"
            >
          </div>
          
          <div class="form-group">
            <label>选择文件</label>
            <div class="file-upload">
              <input 
                type="file" 
                @change="handleFileUpload"
                ref="fileInput"
                class="file-input"
              >
              <div class="upload-area" @click="$refs.fileInput.click()">
                <span class="upload-icon">📁</span>
                <p>点击选择文件或拖拽文件到这里</p>
                <span v-if="newDocument.file" class="file-name">{{ newDocument.file.name }}</span>
              </div>
            </div>
          </div>

          <div class="form-group">
            <label>描述</label>
            <textarea 
              v-model="newDocument.description" 
              placeholder="文档描述"
              rows="3"
            ></textarea>
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeUploadDocumentForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" class="btn-submit">
              上传文档
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 添加团队成员表单 -->
    <div v-if="showAddMemberForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>添加团队成员</h3>
          <button @click="closeAddMemberForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="addTeamMember" class="member-form">
          <div class="form-group">
            <label>成员姓名 *</label>
            <input 
              v-model="newMember.name" 
              type="text" 
              required 
              placeholder="输入成员姓名"
            >
          </div>
          
          <div class="form-group">
            <label>邮箱</label>
            <input 
              v-model="newMember.email" 
              type="email" 
              placeholder="成员邮箱"
            >
          </div>

          <div class="form-group">
            <label>角色 *</label>
            <select v-model="newMember.role" required>
              <option value="">选择角色</option>
              <option value="项目经理">项目经理</option>
              <option value="开发人员">开发人员</option>
              <option value="设计师">设计师</option>
              <option value="测试人员">测试人员</option>
              <option value="产品经理">产品经理</option>
            </select>
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeAddMemberForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" class="btn-submit">
              添加成员
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 创建讨论表单 -->
    <div v-if="showCreateDiscussionForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>新建讨论</h3>
          <button @click="closeCreateDiscussionForm" class="btn-close">&times;</button>
        </div>
        
        <form @submit.prevent="createDiscussion" class="discussion-form">
          <div class="form-group">
            <label>讨论标题 *</label>
            <input 
              v-model="newDiscussion.title" 
              type="text" 
              required 
              placeholder="输入讨论标题"
            >
          </div>
          
          <div class="form-group">
            <label>内容 *</label>
            <textarea 
              v-model="newDiscussion.content" 
              placeholder="详细描述你的想法或问题"
              rows="5"
              required
            ></textarea>
          </div>
          
          <div class="form-actions">
            <button type="button" @click="closeCreateDiscussionForm" class="btn-cancel">
              取消
            </button>
            <button type="submit" class="btn-submit">
              发布讨论
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "ProjectDetail",
  data() {
    return {
      project: null,
      projectTasks: [],
      loading: true,
      error: null,
      activeTab: "overview",
      showEditForm: false,
      showCreateTaskForm: false,
      showCreateMilestoneForm: false,
      showUploadDocumentForm: false,
      showAddMemberForm: false,
      showCreateDiscussionForm: false,
      updating: false,
      creatingTask: false,
      taskStatusFilter: "",
      taskPriorityFilter: "",
      newComment: "",
      tabs: [
        { id: "overview", name: "概览", icon: "📊", badge: null },
        { id: "timeline", name: "时间线", icon: "🎯", badge: null },
        { id: "documents", name: "文档", icon: "📄", badge: null },
        { id: "team", name: "团队", icon: "👥", badge: null },
        { id: "discussions", name: "讨论", icon: "💬", badge: null },
        { id: "settings", name: "设置", icon: "⚙️", badge: null }
      ],
      editingProject: {
        id: null,
        name: "",
        description: "",
        status: "",
        progress: 0,
        manager: ""
      },
      newTask: {
        title: "",
        description: "",
        assignee: "",
        priority: "中",
        due_date: ""
      },
      // 里程碑数据
      milestones: [
        {
          id: 1,
          title: "需求分析完成",
          description: "完成项目需求分析和功能规划",
          due_date: "2024-02-15",
          progress: 100,
          completed: true
        },
        {
          id: 2,
          title: "UI设计完成",
          description: "完成所有页面和组件的UI设计",
          due_date: "2024-03-01",
          progress: 75,
          completed: false
        },
        {
          id: 3,
          title: "核心功能开发",
          description: "完成主要功能模块的开发",
          due_date: "2024-04-15",
          progress: 30,
          completed: false
        }
      ],
      newMilestone: {
        title: "",
        description: "",
        due_date: "",
        progress: 0
      },
      // 文档数据
      documents: [
        {
          id: 1,
          name: "项目需求文档.pdf",
          type: "pdf",
          size: "2.4 MB",
          uploaded_by: "张三",
          upload_date: "2024-01-20"
        },
        {
          id: 2,
          name: "UI设计稿.sketch",
          type: "sketch",
          size: "5.7 MB",
          uploaded_by: "李四",
          upload_date: "2024-01-25"
        }
      ],
      newDocument: {
        name: "",
        description: "",
        file: null
      },
      // 团队成员数据
      teamMembers: [
        {
          id: 1,
          name: "张三",
          email: "zhangsan@company.com",
          role: "项目经理",
          taskCount: 12,
          completedTasks: 8
        },
        {
          id: 2,
          name: "李四",
          email: "lisi@company.com",
          role: "前端开发",
          taskCount: 15,
          completedTasks: 10
        },
        {
          id: 3,
          name: "王五",
          email: "wangwu@company.com",
          role: "后端开发",
          taskCount: 8,
          completedTasks: 6
        }
      ],
      newMember: {
        name: "",
        email: "",
        role: ""
      },
      // 讨论区数据
      discussions: [
        {
          id: 1,
          title: "关于项目架构的讨论",
          content: "大家觉得我们应该采用微服务架构还是单体架构？",
          author: "张三",
          created_at: "2024-01-28 14:30",
          likes: 5,
          comments: [
            {
              id: 1,
              author: "李四",
              content: "我建议采用微服务架构，便于后期扩展",
              created_at: "2024-01-28 15:20"
            }
          ],
          showComments: false
        }
      ],
      newDiscussion: {
        title: "",
        content: ""
      },
      // 项目设置
      projectSettings: {
        name: "",
        description: "",
        manager: "",
        status: "",
        progress: 0
      }
    };
  },
  computed: {
    filteredTasks() {
      let filtered = this.projectTasks;

      if (this.taskStatusFilter) {
        filtered = filtered.filter(task => task.status === this.taskStatusFilter);
      }

      if (this.taskPriorityFilter) {
        filtered = filtered.filter(task => task.priority === this.taskPriorityFilter);
      }

      return filtered;
    },
    totalTasks() {
      return this.projectTasks.length;
    },
    completedTasks() {
      return this.projectTasks.filter(t => t.status === "已完成").length;
    },
    inProgressTasks() {
      return this.projectTasks.filter(t => t.status === "进行中").length;
    },
    pendingTasks() {
      return this.projectTasks.filter(t => t.status === "待处理").length;
    },
    progressColor() {
      if (this.project.progress < 30) return 'progress-low';
      if (this.project.progress < 70) return 'progress-medium';
      return 'progress-high';
    }
  },
  async mounted() {
    await this.fetchProjectDetail();
    this.initializeSettings();
  },
  methods: {
    async fetchProjectDetail() {
      this.loading = true;
      this.error = null;
      
      try {
        const projectId = this.$route.params.id;
        
        // 获取项目信息
        const projectResponse = await axios.get(`http://localhost:5000/api/projects/${projectId}`);
        this.project = projectResponse.data.data;
        
        // 获取所有任务
        const tasksResponse = await axios.get("http://localhost:5000/api/tasks");
        // 过滤出属于当前项目的任务
        this.projectTasks = tasksResponse.data.data.filter(task => task.project_id == projectId);
        
      } catch (error) {
        console.error("获取项目详情失败:", error);
        if (error.response && error.response.status === 404) {
          this.error = "项目不存在";
        } else {
          this.error = "加载项目详情失败，请检查网络连接";
        }
      } finally {
        this.loading = false;
      }
    },

    initializeSettings() {
      if (this.project) {
        this.projectSettings = { ...this.project };
      }
    },

    async updateProject() {
      this.updating = true;
      
      try {
        const response = await axios.put(
          `http://localhost:5000/api/projects/${this.editingProject.id}`,
          this.editingProject
        );

        this.project = response.data.data;
        this.closeEditForm();
        alert("项目更新成功！");
        
      } catch (error) {
        console.error("更新项目失败:", error);
        alert("更新项目失败，请重试");
      } finally {
        this.updating = false;
      }
    },

    async createTask() {
      this.creatingTask = true;
      
      try {
        if (!this.newTask.title.trim()) {
          alert("请输入任务标题");
          return;
        }

        // 设置任务关联的项目ID
        this.newTask.project_id = this.project.id;

        const response = await axios.post(
          "http://localhost:5000/api/tasks", 
          this.newTask
        );
        
        this.projectTasks.push(response.data.data);
        this.closeCreateTaskForm();
        alert("任务创建成功！");
        
      } catch (error) {
        console.error("创建任务失败:", error);
        alert("创建任务失败，请重试");
      } finally {
        this.creatingTask = false;
      }
    },

    async updateTaskStatus(taskId, newStatus) {
      try {
        const response = await axios.put(
          `http://localhost:5000/api/tasks/${taskId}`,
          { status: newStatus }
        );

        // 更新本地数据
        const taskIndex = this.projectTasks.findIndex(task => task.id === taskId);
        if (taskIndex !== -1) {
          this.projectTasks[taskIndex].status = newStatus;
        }
      } catch (error) {
        console.error("更新任务状态失败:", error);
        alert("更新任务状态失败，请重试");
      }
    },

    // 里程碑相关方法
    createMilestone() {
      if (!this.newMilestone.title.trim()) {
        alert("请输入里程碑标题");
        return;
      }

      const newId = this.milestones.length > 0 ? Math.max(...this.milestones.map(m => m.id)) + 1 : 1;
      this.milestones.push({
        id: newId,
        ...this.newMilestone,
        completed: false
      });

      this.closeCreateMilestoneForm();
      alert("里程碑创建成功！");
    },

    toggleMilestoneStatus(milestone) {
      milestone.completed = !milestone.completed;
      milestone.progress = milestone.completed ? 100 : 0;
    },

    editMilestone(milestone) {
      // 在实际应用中，这里可以打开编辑表单
      alert(`编辑里程碑: ${milestone.title}`);
    },

    deleteMilestone(milestoneId) {
      if (confirm("确定要删除这个里程碑吗？")) {
        this.milestones = this.milestones.filter(m => m.id !== milestoneId);
      }
    },

    // 文档相关方法
    getDocumentIcon(type) {
      const icons = {
        pdf: "📕",
        doc: "📘",
        docx: "📘",
        sketch: "🎨",
        image: "🖼️",
        default: "📄"
      };
      return icons[type] || icons.default;
    },

    handleFileUpload(event) {
      const file = event.target.files[0];
      if (file) {
        this.newDocument.file = file;
      }
    },

    uploadDocument() {
      if (!this.newDocument.name.trim() || !this.newDocument.file) {
        alert("请填写文档名称并选择文件");
        return;
      }

      // 模拟文件上传
      const newId = this.documents.length > 0 ? Math.max(...this.documents.map(d => d.id)) + 1 : 1;
      const fileType = this.newDocument.file.name.split('.').pop();
      
      this.documents.push({
        id: newId,
        name: this.newDocument.name,
        type: fileType,
        size: this.formatFileSize(this.newDocument.file.size),
        uploaded_by: "当前用户",
        upload_date: new Date().toLocaleDateString('zh-CN')
      });

      this.closeUploadDocumentForm();
      alert("文档上传成功！");
    },

    formatFileSize(bytes) {
      if (bytes === 0) return '0 Bytes';
      const k = 1024;
      const sizes = ['Bytes', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },

    downloadDocument(document) {
      // 模拟下载
      alert(`开始下载: ${document.name}`);
    },

    deleteDocument(documentId) {
      if (confirm("确定要删除这个文档吗？")) {
        this.documents = this.documents.filter(d => d.id !== documentId);
      }
    },

    // 团队成员相关方法
    getInitials(name) {
      return name.split('').slice(0, 2).join('').toUpperCase();
    },

    addTeamMember() {
      if (!this.newMember.name.trim() || !this.newMember.role) {
        alert("请填写成员姓名和角色");
        return;
      }

      const newId = this.teamMembers.length > 0 ? Math.max(...this.teamMembers.map(m => m.id)) + 1 : 1;
      this.teamMembers.push({
        id: newId,
        ...this.newMember,
        taskCount: 0,
        completedTasks: 0
      });

      this.closeAddMemberForm();
      alert("团队成员添加成功！");
    },

    editMemberRole(member) {
      const newRole = prompt("请输入新的角色:", member.role);
      if (newRole && newRole.trim()) {
        member.role = newRole.trim();
      }
    },

    removeMember(memberId) {
      if (confirm("确定要移除这个团队成员吗？")) {
        this.teamMembers = this.teamMembers.filter(m => m.id !== memberId);
      }
    },

    // 讨论区相关方法
    createDiscussion() {
      if (!this.newDiscussion.title.trim() || !this.newDiscussion.content.trim()) {
        alert("请填写讨论标题和内容");
        return;
      }

      const newId = this.discussions.length > 0 ? Math.max(...this.discussions.map(d => d.id)) + 1 : 1;
      this.discussions.unshift({
        id: newId,
        ...this.newDiscussion,
        author: "当前用户",
        created_at: new Date().toLocaleString('zh-CN'),
        likes: 0,
        comments: [],
        showComments: false
      });

      this.closeCreateDiscussionForm();
      alert("讨论发布成功！");
    },

    toggleLike(discussion) {
      discussion.likes += 1;
    },

    showComments(discussion) {
      discussion.showComments = !discussion.showComments;
    },

    addComment(discussion) {
      if (!this.newComment.trim()) {
        alert("请输入评论内容");
        return;
      }

      const newId = discussion.comments.length > 0 ? Math.max(...discussion.comments.map(c => c.id)) + 1 : 1;
      discussion.comments.push({
        id: newId,
        author: "当前用户",
        content: this.newComment,
        created_at: new Date().toLocaleString('zh-CN')
      });

      this.newComment = "";
    },

    editDiscussion(discussion) {
      // 在实际应用中，这里可以打开编辑表单
      alert(`编辑讨论: ${discussion.title}`);
    },

    deleteDiscussion(discussionId) {
      if (confirm("确定要删除这个讨论吗？")) {
        this.discussions = this.discussions.filter(d => d.id !== discussionId);
      }
    },

    // 设置相关方法
    saveSettings() {
      // 在实际应用中，这里会调用API保存设置
      this.project = { ...this.project, ...this.projectSettings };
      alert("项目设置已保存！");
    },

    resetSettings() {
      this.projectSettings = { ...this.project };
    },

    confirmDeleteProject() {
      if (confirm("确定要删除这个项目吗？此操作将删除所有相关数据且不可恢复！")) {
        this.deleteProject();
      }
    },

    async deleteProject() {
      try {
        await axios.delete(`http://localhost:5000/api/projects/${this.project.id}`);
        alert("项目删除成功！");
        this.$router.push('/projects');
      } catch (error) {
        console.error("删除项目失败:", error);
        alert("删除项目失败，请重试");
      }
    },

    // 导出项目数据
    exportProjectData() {
      const data = {
        project: this.project,
        tasks: this.projectTasks,
        milestones: this.milestones,
        documents: this.documents,
        teamMembers: this.teamMembers,
        discussions: this.discussions,
        exportTime: new Date().toISOString()
      };
      
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `project-${this.project.name}-export-${new Date().toISOString().split('T')[0]}.json`;
      link.click();
      URL.revokeObjectURL(url);
    },

    // 表单关闭方法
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

    closeCreateTaskForm() {
      this.showCreateTaskForm = false;
      this.newTask = {
        title: "",
        description: "",
        assignee: "",
        priority: "中",
        due_date: ""
      };
    },

    closeCreateMilestoneForm() {
      this.showCreateMilestoneForm = false;
      this.newMilestone = {
        title: "",
        description: "",
        due_date: "",
        progress: 0
      };
    },

    closeUploadDocumentForm() {
      this.showUploadDocumentForm = false;
      this.newDocument = {
        name: "",
        description: "",
        file: null
      };
    },

    closeAddMemberForm() {
      this.showAddMemberForm = false;
      this.newMember = {
        name: "",
        email: "",
        role: ""
      };
    },

    closeCreateDiscussionForm() {
      this.showCreateDiscussionForm = false;
      this.newDiscussion = {
        title: "",
        content: ""
      };
    },

    editTask(task) {
      // 这里可以跳转到任务编辑页面，或者打开任务编辑模态框
      alert(`编辑任务: ${task.title}`);
      // 在实际项目中，这里可以打开任务编辑表单
    },

    openEditForm() {
      this.editingProject = { ...this.project };
      this.showEditForm = true;
    },

    isOverdue(task) {
      if (!task.due_date) return false;
      
      const dueDate = new Date(task.due_date);
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      
      return dueDate < today && task.status !== "已完成";
    }
  }
};
</script>

<style scoped>
.project-detail-page {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
  min-height: 100vh;
}

/* 加载和错误状态 */
.loading, .error {
  text-align: center;
  padding: 60px 20px;
  color: #7f8c8d;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 5px solid #f3f3f3;
  border-top: 5px solid #42b883;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error {
  color: #e74c3c;
}

/* 页面头部 */
.page-header {
  margin-bottom: 30px;
}

.back-btn {
  background: none;
  border: none;
  color: #42b883;
  cursor: pointer;
  font-size: 1rem;
  margin-bottom: 20px;
  padding: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.back-btn:hover {
  color: #369870;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.project-title-section {
  display: flex;
  align-items: center;
  gap: 15px;
}

.project-title-section h1 {
  color: #2c3e50;
  margin: 0;
  font-size: 2.5rem;
}

.project-status {
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 0.9rem;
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

.header-actions {
  display: flex;
  gap: 15px;
}

.project-description {
  color: #7f8c8d;
  font-size: 1.2rem;
  line-height: 1.6;
  margin: 0;
}

/* 标签页导航 */
.tab-navigation {
  display: flex;
  background: white;
  border-radius: 12px;
  padding: 8px;
  margin-bottom: 30px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  overflow-x: auto;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: none;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1rem;
  color: #7f8c8d;
  transition: all 0.3s ease;
  white-space: nowrap;
  flex: 1;
  justify-content: center;
}

.tab-btn:hover {
  background: #f8f9fa;
  color: #2c3e50;
}

.tab-btn.active {
  background: #42b883;
  color: white;
  box-shadow: 0 2px 8px rgba(66, 184, 131, 0.3);
}

.tab-icon {
  font-size: 1.2rem;
}

.tab-badge {
  background: #e74c3c;
  color: white;
  padding: 2px 6px;
  border-radius: 10px;
  font-size: 0.7rem;
  font-weight: bold;
}

/* 标签页内容 */
.tab-content {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 概览标签页样式 */
.project-overview {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
  margin-bottom: 30px;
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.overview-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: transform 0.2s;
}

.overview-card:hover {
  transform: translateY(-2px);
}

.card-icon {
  font-size: 2rem;
}

.card-content {
  flex: 1;
}

.card-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 5px;
}

.card-label {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.progress-section {
  margin-top: 30px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.progress-header h3 {
  margin: 0;
  color: #2c3e50;
}

.progress-bar {
  height: 12px;
  background: #ecf0f1;
  border-radius: 6px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 6px;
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

/* 项目任务样式 */
.project-tasks {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.tasks-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.tasks-header h2 {
  color: #2c3e50;
  margin: 0;
}

.tasks-filter {
  display: flex;
  gap: 15px;
}

.filter-select {
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
}

/* 任务统计 */
.tasks-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 15px;
  margin-bottom: 25px;
}

.task-stat {
  text-align: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-count {
  display: block;
  font-size: 1.5rem;
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-label {
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* 任务列表 */
.tasks-list {
  display: grid;
  gap: 15px;
}

.task-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid transparent;
  transition: all 0.3s ease;
}

.task-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.task-card.overdue {
  border-left-color: #e74c3c;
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
  font-size: 1.1rem;
}

.task-description {
  color: #7f8c8d;
  margin: 0 0 12px 0;
  line-height: 1.4;
}

.task-meta {
  display: flex;
  gap: 20px;
}

.meta-item {
  font-size: 0.9rem;
}

.meta-label {
  color: #7f8c8d;
  margin-right: 5px;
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
  gap: 8px;
  flex-wrap: wrap;
}

.priority-badge, .status-badge, .overdue-badge {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: bold;
  text-transform: uppercase;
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
  gap: 10px;
  align-items: center;
}

.status-select {
  padding: 6px 10px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
  font-size: 0.8rem;
}

.btn-edit-small {
  padding: 6px 12px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

.btn-edit-small:hover {
  background: #2980b9;
}

/* 空状态 */
.empty-tasks, .empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #7f8c8d;
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 20px;
}

.empty-tasks p, .empty-state p {
  margin-bottom: 20px;
  font-size: 1.1rem;
}

/* 时间线样式 */
.timeline-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.timeline-container {
  margin-top: 20px;
}

.timeline {
  position: relative;
  padding-left: 30px;
}

.milestone-item {
  position: relative;
  margin-bottom: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.milestone-item:hover {
  transform: translateX(5px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.milestone-item.completed {
  background: #e8f5e8;
  border-left: 4px solid #42b883;
}

.milestone-marker {
  position: absolute;
  left: -45px;
  top: 25px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.marker-dot {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #42b883;
  border: 3px solid white;
  box-shadow: 0 0 0 3px #42b883;
  z-index: 2;
}

.milestone-item.completed .marker-dot {
  background: #42b883;
}

.milestone-item:not(.completed) .marker-dot {
  background: #f39c12;
}

.marker-line {
  width: 2px;
  height: calc(100% + 10px);
  background: #e0e0e0;
  margin-top: 10px;
}

.milestone-item:last-child .marker-line {
  display: none;
}

.milestone-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
}

.milestone-header h3 {
  margin: 0;
  color: #2c3e50;
}

.milestone-date {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.milestone-description {
  color: #7f8c8d;
  margin-bottom: 15px;
  line-height: 1.5;
}

.milestone-progress {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 15px;
}

.milestone-actions {
  display: flex;
  gap: 10px;
}

/* 文档管理样式 */
.documents-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.documents-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.document-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.document-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.document-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.document-info {
  flex: 1;
}

.document-info h3 {
  margin: 0 0 5px 0;
  color: #2c3e50;
}

.document-meta {
  color: #7f8c8d;
  font-size: 0.8rem;
  margin: 0;
}

.document-actions {
  display: flex;
  gap: 8px;
}

/* 团队管理样式 */
.team-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.team-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.team-member-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.team-member-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.member-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: #42b883;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 1.2rem;
  flex-shrink: 0;
}

.member-info {
  flex: 1;
}

.member-info h3 {
  margin: 0 0 5px 0;
  color: #2c3e50;
}

.member-role {
  color: #42b883;
  font-weight: 500;
  margin: 0 0 5px 0;
}

.member-email {
  color: #7f8c8d;
  font-size: 0.8rem;
  margin: 0;
}

.member-stats {
  display: flex;
  gap: 15px;
  margin-right: 15px;
}

.stat {
  text-align: center;
}

.stat-number {
  display: block;
  font-size: 1.2rem;
  font-weight: bold;
  color: #2c3e50;
}

.stat-label {
  font-size: 0.7rem;
  color: #7f8c8d;
}

.member-actions {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

/* 讨论区样式 */
.discussions-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.discussions-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-top: 20px;
}

.discussion-card {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  transition: all 0.3s ease;
}

.discussion-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.discussion-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.discussion-author {
  display: flex;
  align-items: center;
  gap: 10px;
}

.author-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #3498db;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
}

.author-avatar.small {
  width: 30px;
  height: 30px;
  font-size: 0.8rem;
}

.author-info h3 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 1rem;
}

.discussion-date {
  color: #7f8c8d;
  font-size: 0.8rem;
}

.discussion-actions {
  display: flex;
  gap: 8px;
}

.discussion-content {
  margin-bottom: 15px;
}

.discussion-content h4 {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.discussion-content p {
  color: #7f8c8d;
  line-height: 1.5;
  margin: 0;
}

.discussion-footer {
  display: flex;
  gap: 15px;
}

.btn-like, .btn-comments {
  background: none;
  border: none;
  color: #7f8c8d;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: 4px;
  transition: all 0.3s;
}

.btn-like:hover, .btn-comments:hover {
  background: #e9ecef;
  color: #2c3e50;
}

.comments-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e0e0e0;
}

.comment-item {
  margin-bottom: 15px;
  padding: 15px;
  background: white;
  border-radius: 8px;
}

.comment-author {
  display: flex;
  gap: 10px;
}

.comment-content {
  flex: 1;
}

.comment-content strong {
  color: #2c3e50;
  display: block;
  margin-bottom: 5px;
}

.comment-content p {
  color: #7f8c8d;
  margin: 0 0 5px 0;
  line-height: 1.4;
}

.comment-date {
  color: #bdc3c7;
  font-size: 0.7rem;
}

.add-comment {
  margin-top: 15px;
}

.add-comment textarea {
  width: 100%;
  margin-bottom: 10px;
  resize: vertical;
}

/* 设置页面样式 */
.settings-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.settings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 30px;
  margin-bottom: 30px;
}

.settings-card {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
}

.settings-card h3 {
  margin: 0 0 20px 0;
  color: #2c3e50;
  font-size: 1.2rem;
}

.setting-item {
  margin-bottom: 20px;
}

.setting-item label {
  display: block;
  margin-bottom: 8px;
  font-weight: bold;
  color: #2c3e50;
}

.setting-item input,
.setting-item select,
.setting-item textarea {
  width: 100%;
}

.danger-zone {
  border: 2px solid #e74c3c;
}

.danger-zone h3 {
  color: #e74c3c;
}

.danger-zone p {
  color: #7f8c8d;
  margin-bottom: 15px;
  font-size: 0.9rem;
}

.settings-actions {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
}

/* 按钮样式 */
.btn-primary, .btn-secondary, .btn-edit, .btn-export, .btn-danger {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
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

.btn-edit {
  background: #3498db;
  color: white;
}

.btn-edit:hover {
  background: #2980b9;
}

.btn-export {
  background: #9b59b6;
  color: white;
}

.btn-export:hover {
  background: #8e44ad;
}

.btn-danger {
  background: #e74c3c;
  color: white;
}

.btn-danger:hover {
  background: #c0392b;
}

.btn-status {
  padding: 6px 12px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

.btn-status.completed {
  background: #42b883;
  color: white;
}

.btn-status.pending {
  background: #f39c12;
  color: white;
}

.btn-download {
  background: #3498db;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

.btn-download:hover {
  background: #2980b9;
}

.btn-delete {
  background: #e74c3c;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

.btn-delete:hover {
  background: #c0392b;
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
.project-form, .task-form, .milestone-form, .document-form, .member-form, .discussion-form {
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
  box-shadow: 0 0 0 2px rgba(66, 184, 131, 0.2);
}

.file-upload {
  margin-top: 8px;
}

.file-input {
  display: none;
}

.upload-area {
  border: 2px dashed #dcdfe6;
  border-radius: 6px;
  padding: 30px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.upload-area:hover {
  border-color: #42b883;
  background: #f8f9fa;
}

.upload-icon {
  font-size: 2rem;
  display: block;
  margin-bottom: 10px;
}

.file-name {
  display: block;
  margin-top: 10px;
  color: #42b883;
  font-weight: 500;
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

/* 响应式设计 */
@media (max-width: 1024px) {
  .header-content {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .header-actions {
    justify-content: stretch;
  }
  
  .header-actions button {
    flex: 1;
  }
  
  .tab-navigation {
    flex-wrap: wrap;
  }
  
  .settings-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .project-detail-page {
    padding: 15px;
  }
  
  .project-title-section {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .project-title-section h1 {
    font-size: 2rem;
  }
  
  .tasks-header {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .tasks-filter {
    justify-content: stretch;
  }
  
  .task-card {
    flex-direction: column;
    align-items: stretch;
    gap: 15px;
  }
  
  .task-main {
    flex-direction: column;
    gap: 15px;
  }
  
  .task-meta {
    flex-direction: column;
    gap: 8px;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .overview-cards {
    grid-template-columns: 1fr;
  }
  
  .documents-grid, .team-grid {
    grid-template-columns: 1fr;
  }
  
  .team-member-card {
    flex-direction: column;
    text-align: center;
  }
  
  .member-stats {
    margin-right: 0;
    margin-top: 10px;
  }
  
  .member-actions {
    flex-direction: row;
    margin-top: 10px;
  }
  
  .discussion-header {
    flex-direction: column;
    gap: 15px;
  }
  
  .discussion-actions {
    align-self: flex-end;
  }
  
  .timeline {
    padding-left: 0;
  }
  
  .milestone-marker {
    display: none;
  }
}
</style>