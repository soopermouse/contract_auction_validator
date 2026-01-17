<template>
  <div class="home">
    <div class="hero bg-gradient-to-r from-blue-500 to-purple-600 text-white p-8 rounded-lg mb-8">
      <h1 class="text-4xl font-bold mb-4">Contract Auction Validation System</h1>
      <p class="text-xl">AI-powered validation and comparison of contract offers</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
      <div class="card bg-white p-6 rounded-lg shadow-md">
        <h3 class="text-xl font-bold mb-2 text-blue-600">📋 Contract Management</h3>
        <p>Create and manage contract templates with validation rules</p>
      </div>

      <div class="card bg-white p-6 rounded-lg shadow-md">
        <h3 class="text-xl font-bold mb-2 text-green-600">🤖 AI Analysis</h3>
        <p>Automated scoring and ranking of offers using machine learning</p>
      </div>

      <div class="card bg-white p-6 rounded-lg shadow-md">
        <h3 class="text-xl font-bold mb-2 text-purple-600">📊 Real-time Dashboard</h3>
        <p>Monitor offers and receive instant notifications</p>
      </div>
    </div>

    <div class="actions grid grid-cols-1 md:grid-cols-2 gap-4">
      <router-link to="/contracts" class="btn-primary">
        View Contracts
      </router-link>
      <router-link to="/dashboard" class="btn-secondary">
        Go to Dashboard
      </router-link>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.hero {
  text-align: center;
}

.card {
  transition: transform 0.3s;
}

.card:hover {
  transform: translateY(-5px);
}

.btn-primary, .btn-secondary {
  display: block;
  text-align: center;
  padding: 15px;
  border-radius: 8px;
  font-size: 18px;
  font-weight: bold;
  text-decoration: none;
  transition: all 0.3s;
}

.btn-primary {
  background: linear-gradient(to right, #3b82f6, #1d4ed8);
  color: white;
}

.btn-primary:hover {
  background: linear-gradient(to right, #1d4ed8, #1e40af);
}

.btn-secondary {
  background: linear-gradient(to right, #8b5cf6, #7c3aed);
  color: white;
}

.btn-secondary:hover {
  background: linear-gradient(to right, #7c3aed, #6d28d9);
}
</style>