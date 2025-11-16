<template>
  <div id="app">
    <nav>
      <router-link to="/">仪表板</router-link> |
      <router-link to="/projects">项目列表</router-link> |
      <router-link to="/tasks">任务管理</router-link> |
      <router-link to="/about">关于</router-link>
    </nav>
    <router-view />
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style lang="scss">
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  min-height: 100vh;
  background: #f8f9fa;
}

nav {
  padding: 20px 30px;
  text-align: center;
  background: white;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  margin-bottom: 0;
  position: sticky;
  top: 0;
  z-index: 100;
  
  a {
    font-weight: bold;
    color: #2c3e50;
    text-decoration: none;
    padding: 8px 16px;
    border-radius: 6px;
    transition: all 0.3s ease;
    margin: 0 5px;

    &:hover {
      background: #f8f9fa;
      color: #42b983;
      transform: translateY(-2px);
    }

    &.router-link-exact-active {
      color: #42b983;
      background: #f8f9fa;
      box-shadow: 0 2px 8px rgba(66, 184, 131, 0.2);
    }
  }
}

/* 全局样式优化 */
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  margin: 0;
  background: #f8f9fa;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', sans-serif;
  line-height: 1.6;
}

/* 滚动条样式优化 */
::-webkit-scrollbar {
  width: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 全局按钮样式 */
button {
  font-family: inherit;
  cursor: pointer;
  border: none;
  outline: none;
  transition: all 0.3s ease;
  
  &:disabled {
    cursor: not-allowed;
    opacity: 0.6;
  }
}

/* 全局输入框样式 */
input, textarea, select {
  font-family: inherit;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 8px 12px;
  transition: border-color 0.3s;
  
  &:focus {
    outline: none;
    border-color: #42b983;
    box-shadow: 0 0 0 2px rgba(66, 184, 131, 0.2);
  }
}

/* 全局卡片阴影 */
.card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  transition: box-shadow 0.3s ease;
  
  &:hover {
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  nav {
    padding: 15px 20px;
    
    a {
      display: inline-block;
      margin: 2px;
      padding: 6px 12px;
      font-size: 0.9rem;
    }
  }
}

@media (max-width: 480px) {
  nav {
    padding: 10px 15px;
    
    a {
      display: block;
      margin: 5px 0;
      padding: 8px 12px;
    }
  }
}
</style>