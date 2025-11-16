<template>
  <div class="home">
    <h1>API连接测试</h1>

    <div v-if="loading">正在连接后端API...</div>
    <div v-else-if="error" class="error">连接失败: {{ error }}</div>
    <div v-else class="success">
      ✅ 后端API连接成功！
      <p>项目数量: {{ projectsCount }}</p>
    </div>

    <button @click="testConnection">测试连接</button>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "HomeView",
  data() {
    return {
      loading: false,
      error: null,
      projectsCount: 0,
    };
  },
  mounted() {
    this.testConnection();
  },
  methods: {
    async testConnection() {
      this.loading = true;
      this.error = null;

      try {
        console.log("开始测试API连接...");

        // 测试最基本的连接
        const response = await axios.get("http://localhost:5000/api/projects", {
          timeout: 5000, // 5秒超时
        });

        console.log("API响应:", response);
        this.projectsCount = response.data.data.length;
        console.log("项目数量:", this.projectsCount);
      } catch (error) {
        console.error("API连接错误:", error);
        this.error = this.getErrorMessage(error);
      } finally {
        this.loading = false;
      }
    },
    getErrorMessage(error) {
      if (error.code === "ECONNREFUSED") {
        return "无法连接到服务器，请确保Flask后端正在运行";
      } else if (error.response) {
        return `服务器返回错误: ${error.response.status}`;
      } else if (error.request) {
        return "没有收到服务器响应";
      } else {
        return error.message;
      }
    },
  },
};
</script>

<style scoped>
.home {
  padding: 20px;
  text-align: center;
}

.error {
  color: red;
  background: #ffeaea;
  padding: 10px;
  border-radius: 4px;
  margin: 10px 0;
}

.success {
  color: green;
  background: #eaffea;
  padding: 10px;
  border-radius: 4px;
  margin: 10px 0;
}

button {
  padding: 10px 20px;
  background: #42b883;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 20px;
}

button:hover {
  background: #369870;
}
</style>
