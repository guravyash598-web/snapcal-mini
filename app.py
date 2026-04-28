<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
    <title>SnapCal AI - Advanced Calorie Tracker with AI Vision</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,100..900;1,100..900&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        /* Auth Container */
        .auth-container {
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }

        .auth-card {
            background: white;
            border-radius: 32px;
            padding: 40px;
            width: 100%;
            max-width: 450px;
            box-shadow: 0 25px 50px -12px rgba(0,0,0,0.25);
        }

        /* Main App */
        .app-container {
            max-width: 1400px;
            margin: 0 auto;
            display: none;
        }

        /* Sidebar */
        .sidebar {
            background: white;
            border-radius: 32px;
            padding: 24px;
            position: sticky;
            top: 20px;
            height: fit-content;
        }

        .nav-item {
            padding: 12px 16px;
            border-radius: 16px;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 12px;
            color: #64748b;
        }

        .nav-item:hover, .nav-item.active {
            background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
            color: #667eea;
        }

        /* Main Content */
        .main-content {
            background: #f8fafc;
            border-radius: 32px;
            padding: 32px;
        }

        /* Stats Cards */
        .stat-card {
            background: white;
            border-radius: 24px;
            padding: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }

        .stat-card:hover {
            transform: translateY(-2px);
        }

        /* Progress Ring */
        .progress-ring {
            width: 150px;
            height: 150px;
        }

        /* Meal Item */
        .meal-item {
            background: white;
            border-radius: 20px;
            padding: 16px;
            margin-bottom: 12px;
            transition: all 0.2s;
            border: 1px solid #e2e8f0;
        }

        .meal-item:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            transform: translateX(4px);
        }

        /* Upload Area */
        .upload-area {
            border: 2px dashed #cbd5e1;
            border-radius: 24px;
            padding: 40px;
            text-align: center;
            cursor: pointer;
            transition: all 0.2s;
            background: #f1f5f9;
        }

        .upload-area:hover {
            border-color: #667eea;
            background: #f8fafc;
        }

        /* Loading Animation */
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .loading-pulse {
            animation: pulse 1.5s ease-in-out infinite;
        }

        /* Responsive */
        @media (max-width: 768px) {
            .sidebar {
                position: fixed;
                bottom: 0;
                left: 0;
                right: 0;
                z-index: 100;
                border-radius: 32px 32px 0 0;
                padding: 12px;
            }
            
            .nav-links {
                display: flex;
                justify-content: space-around;
            }
            
            .nav-item {
                flex-direction: column;
                text-align: center;
                gap: 4px;
                font-size: 12px;
            }
            
            .main-content {
                margin-bottom: 80px;
            }
        }

        /* Toast Notifications */
        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: white;
            border-radius: 12px;
            padding: 12px 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            z-index: 1000;
            animation: slideIn 0.3s ease;
        }

        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
    </style>
</head>
<body>
    <!-- Auth Container -->
    <div id="authContainer" class="auth-container">
        <div class="auth-card">
            <div style="text-align: center; margin-bottom: 32px;">
                <div style="font-size: 48px;">🍽️</div>
                <h1 style="font-size: 28px; margin-top: 12px;">SnapCal AI</h1>
                <p style="color: #64748b;">AI-Powered Calorie Tracker</p>
            </div>
            
            <div id="loginForm">
                <input type="email" id="loginEmail" placeholder="Email" class="auth-input" style="width: 100%; padding: 14px; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 12px;">
                <input type="password" id="loginPassword" placeholder="Password" class="auth-input" style="width: 100%; padding: 14px; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 20px;">
                <button onclick="login()" class="btn-primary" style="width: 100%; padding: 14px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 12px; font-weight: 600; cursor: pointer;">Login</button>
                <p style="text-align: center; margin-top: 16px; color: #64748b;">New user? <a href="#" onclick="showRegister()" style="color: #667eea;">Create Account</a></p>
            </div>
            
            <div id="registerForm" style="display: none;">
                <input type="text" id="regName" placeholder="Full Name" class="auth-input" style="width: 100%; padding: 14px; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 12px;">
                <input type="text" id="regUsername" placeholder="Username" class="auth-input" style="width: 100%; padding: 14px; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 12px;">
                <input type="email" id="regEmail" placeholder="Email" class="auth-input" style="width: 100%; padding: 14px; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 12px;">
                <input type="password" id="regPassword" placeholder="Password" class="auth-input" style="width: 100%; padding: 14px; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 20px;">
                <button onclick="register()" class="btn-primary" style="width: 100%; padding: 14px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 12px; font-weight: 600; cursor: pointer;">Register</button>
                <p style="text-align: center; margin-top: 16px;"><a href="#" onclick="showLogin()" style="color: #667eea;">Back to Login</a></p>
            </div>
        </div>
    </div>

    <!-- Main App -->
    <div id="appContainer" class="app-container" style="display: none;">
        <div class="row g-4">
            <!-- Sidebar -->
            <div class="col-md-3">
                <div class="sidebar">
                    <div style="text-align: center; margin-bottom: 24px;">
                        <div style="font-size: 40px;">🍽️</div>
                        <h3 id="userName">SnapCal User</h3>
                        <p id="userEmail" style="color: #64748b; font-size: 12px;"></p>
                    </div>
                    
                    <div class="nav-links">
                        <div class="nav-item active" onclick="showDashboard()">
                            <i class="fas fa-chart-line"></i>
                            <span>Dashboard</span>
                        </div>
                        <div class="nav-item" onclick="showLogMeal()">
                            <i class="fas fa-plus-circle"></i>
                            <span>Log Meal</span>
                        </div>
                        <div class="nav-item" onclick="showHistory()">
                            <i class="fas fa-history"></i>
                            <span>History</span>
                        </div>
                        <div class="nav-item" onclick="showWorkouts()">
                            <i class="fas fa-dumbbell"></i>
                            <span>Workouts</span>
                        </div>
                        <div class="nav-item" onclick="showProfile()">
                            <i class="fas fa-user"></i>
                            <span>Profile</span>
                        </div>
                        <div class="nav-item" onclick="logout()">
                            <i class="fas fa-sign-out-alt"></i>
                            <span>Logout</span>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Main Content -->
            <div class="col-md-9">
                <div id="dashboardView" class="main-content">
                    <!-- Stats Overview -->
                    <div class="row g-3 mb-4">
                        <div class="col-md-3">
                            <div class="stat-card">
                                <div style="color: #64748b; font-size: 14px;">Total Calories</div>
                                <div style="font-size: 32px; font-weight: 700;" id="totalCalories">0</div>
                                <div style="color: #667eea;" id="remainingCalories">Goal: 0</div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card">
                                <div style="color: #64748b; font-size: 14px;">Protein</div>
                                <div style="font-size: 32px; font-weight: 700;" id="totalProtein">0g</div>
                                <div id="proteinProgress" style="height: 4px; background: #e2e8f0; border-radius: 2px; margin-top: 8px;"><div style="width: 0%; height: 100%; background: #10b981; border-radius: 2px;"></div></div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card">
                                <div style="color: #64748b; font-size: 14px;">Carbs</div>
                                <div style="font-size: 32px; font-weight: 700;" id="totalCarbs">0g</div>
                                <div style="height: 4px; background: #e2e8f0; border-radius: 2px; margin-top: 8px;"><div id="carbsBar" style="width: 0%; height: 100%; background: #f59e0b; border-radius: 2px;"></div></div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card">
                                <div style="color: #64748b; font-size: 14px;">Fats</div>
                                <div style="font-size: 32px; font-weight: 700;" id="totalFat">0g</div>
                                <div style="height: 4px; background: #e2e8f0; border-radius: 2px; margin-top: 8px;"><div id="fatBar" style="width: 0%; height: 100%; background: #ef4444; border-radius: 2px;"></div></div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Progress Ring & Chart -->
                    <div class="row g-3 mb-4">
                        <div class="col-md-5">
                            <div class="stat-card text-center">
                                <canvas id="progressChart" width="200" height="200"></canvas>
                                <div style="margin-top: 16px;">
                                    <div id="progressPercentage" style="font-size: 24px; font-weight: 700;">0%</div>
                                    <div style="color: #64748b;">of daily goal</div>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-7">
                            <div class="stat-card">
                                <h5>Weekly Trend</h5>
                                <canvas id="weeklyChart" height="200"></canvas>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Today's Meals -->
                    <div class="stat-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                            <h5>Today's Meals</h5>
                            <button class="btn-sm" onclick="showLogMeal()" style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; padding: 8px 16px; border-radius: 12px;">+ Add Meal</button>
                        </div>
                        <div id="todaysMealsList"></div>
                    </div>
                </div>
                
                <!-- Log Meal View -->
                <div id="logMealView" class="main-content" style="display: none;">
                    <div class="stat-card">
                        <h5 class="mb-4">Log Your Meal</h5>
                        
                        <!-- Search/AI Analysis -->
                        <div class="mb-4">
                            <label class="form-label">Quick Search / AI Analyze</label>
                            <div class="input-group">
                                <input type="text" id="foodSearch" class="form-control" placeholder="e.g., Masala Dosa, Butter Chicken..." style="flex: 1; padding: 12px; border: 1px solid #e2e8f0; border-radius: 12px;">
                                <button onclick="analyzeText()" style="margin-left: 8px; padding: 12px 24px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 12px;">AI Analyze</button>
                            </div>
                        </div>
                        
                        <!-- OR Upload Photo -->
                        <div class="mb-4">
                            <div class="upload-area" onclick="document.getElementById('photoInput').click()">
                                <i class="fas fa-camera" style="font-size: 32px; margin-bottom: 12px;"></i>
                                <div>Snap a photo of your meal</div>
                                <div style="font-size: 12px; color: #64748b;">AI will detect and analyze</div>
                            </div>
                            <input type="file" id="photoInput" accept="image/*" style="display: none;" onchange="analyzePhoto(this)">
                            <div id="photoPreview" style="display: none; margin-top: 12px;">
                                <img id="previewImg" style="max-width: 100%; border-radius: 12px;">
                            </div>
                        </div>
                        
                        <!-- Manual Entry -->
                        <div class="mb-3">
                            <label class="form-label">Or Enter Details Manually</label>
                            <input type="text" id="manualDish" class="form-control mb-2" placeholder="Dish name" style="width: 100%; padding: 12px; border: 1px solid #e2e8f0; border-radius: 12px;">
                            <input type="number" id="manualCalories" class="form-control mb-2" placeholder="Calories" style="width: 100%; padding: 12px; border: 1px solid #e2e8f0; border-radius: 12px;">
                            <select id="mealType" class="form-control mb-2" style="width: 100%; padding: 12px; border: 1px solid #e2e8f0; border-radius: 12px;">
                                <option>Breakfast</option>
                                <option>Lunch</option>
                                <option>Dinner</option>
                                <option>Snack</option>
                            </select>
                            <button onclick="addManualMeal()" style="width: 100%; padding: 12px; background: #10b981; color: white; border: none; border-radius: 12px;">Add to Log</button>
                        </div>
                    </div>
                </div>
                
                <!-- History View -->
                <div id="historyView" class="main-content" style="display: none;">
                    <div class="stat-card">
                        <h5 class="mb-4">Meal History</h5>
                        <div id="historyList"></div>
                    </div>
                </div>
                
                <!-- Workouts View -->
                <div id="workoutsView" class="main-content" style="display: none;">
                    <div class="stat-card">
                        <h5 class="mb-4">Track Your Workouts</h5>
                        <div class="mb-3">
                            <input type="text" id="exerciseName" class="form-control mb-2" placeholder="Exercise name" style="width: 100%; padding: 12px; border: 1px solid #e2e8f0; border-radius: 12px;">
                            <input type="number" id="duration" class="form-control mb-2" placeholder="Duration (minutes)" style="width: 100%; padding: 12px; border: 1px solid #e2e8f0; border-radius: 12px;">
                            <input type="number" id="caloriesBurned" class="form-control mb-2" placeholder="Calories burned" style="width: 100%; padding: 12px; border: 1px solid #e2e8f0; border-radius: 12px;">
                            <button onclick="addWorkout()" style="width: 100%; padding: 12px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 12px;">Log Workout</button>
                        </div>
                        <div id="workoutHistory"></div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let token = null;
        let currentUser = null;
        let weeklyChart = null;
        let progressChart = null;
        let socket = null;

        // API Helper
        async function apiCall(endpoint, options = {}) {
            const response = await fetch(endpoint, {
                ...options,
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`,
                    ...options.headers
                }
            });
            if (!response.ok) {
                throw new Error(await response.text());
            }
            return response.json();
        }

        // Auth Functions
        async function login() {
            const email = document.getElementById('loginEmail').value;
            const password = document.getElementById('loginPassword').value;
            
            try {
                const response = await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });
                const data = await response.json();
                if (response.ok) {
                    token = data.token;
                    currentUser = data.user;
                    localStorage.setItem('snapcal_token', token);
                    localStorage.setItem('snapcal_user', JSON.stringify(currentUser));
                    showToast('Login successful! Welcome back!', 'success');
                    initApp();
                } else {
                    showToast(data.error, 'error');
                }
            } catch (error) {
                showToast('Login failed', 'error');
            }
        }

        async function register() {
            const userData = {
                name: document.getElementById('regName').value,
                username: document.getElementById('regUsername').value,
                email: document.getElementById('regEmail').value,
                password: document.getElementById('regPassword').value
            };
            
            try {
                const response = await fetch('/api/auth/register', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(userData)
                });
                const data = await response.json();
                if (response.ok) {
                    token = data.token;
                    currentUser = data.user;
                    localStorage.setItem('snapcal_token', token);
                    localStorage.setItem('snapcal_user', JSON.stringify(currentUser));
                    showToast('Registration successful!', 'success');
                    initApp();
                } else {
                    showToast(data.error, 'error');
                }
            } catch (error) {
                showToast('Registration failed', 'error');
            }
        }

        function initApp() {
            document.getElementById('authContainer').style.display = 'none';
            document.getElementById('appContainer').style.display = 'block';
            document.getElementById('userName').textContent = currentUser.name || currentUser.username;
            document.getElementById('userEmail').textContent = currentUser.email;
            
            // Initialize socket connection
            socket = io();
            socket.emit('join', { user_id: currentUser.id });
            socket.on('meal_update', (data) => {
                showToast('New meal added!', 'info');
                loadDashboard();
            });
            
            loadDashboard();
        }

        function logout() {
            localStorage.removeItem('snapcal_token');
            localStorage.removeItem('snapcal_user');
            location.reload();
        }

        // Load Dashboard
        async function loadDashboard() {
            try {
                const stats = await apiCall('/api/dashboard/today');
                document.getElementById('totalCalories').textContent = stats.total_calories;
                document.getElementById('remainingCalories').textContent = `${stats.remaining_calories} remaining`;
                document.getElementById('totalProtein').textContent = `${Math.round(stats.total_protein)}g`;
                document.getElementById('totalCarbs').textContent = `${Math.round(stats.total_carbs)}g`;
                document.getElementById('totalFat').textContent = `${Math.round(stats.total_fat)}g`;
                
                // Update progress bars
                const proteinPct = (stats.total_protein / stats.protein_goal) * 100;
                document.querySelector('#proteinProgress div').style.width = `${Math.min(100, proteinPct)}%`;
                document.getElementById('carbsBar').style.width = `${Math.min(100, (stats.total_carbs / stats.carb_goal) * 100)}%`;
                document.getElementById('fatBar').style.width = `${Math.min(100, (stats.total_fat / stats.fat_goal) * 100)}%`;
                document.getElementById('progressPercentage').textContent = `${Math.round(stats.progress_percentage)}%`;
                
                // Update progress ring chart
                if (progressChart) progressChart.destroy();
                const ctx = document.getElementById('progressChart').getContext('2d');
                progressChart = new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        datasets: [{
                            data: [stats.total_calories, stats.daily_goal - stats.total_calories],
                            backgroundColor: ['#667eea', '#e2e8f0'],
                            borderWidth: 0
                        }]
                    },
                    options: {
                        cutout: '70%',
                        plugins: { legend: { display: false } }
                    }
                });
                
                // Load weekly chart
                const weekly = await apiCall('/api/dashboard/weekly');
                if (weeklyChart) weeklyChart.destroy();
                const weeklyCtx = document.getElementById('weeklyChart').getContext('2d');
                weeklyChart = new Chart(weeklyCtx, {
                    type: 'line',
                    data: {
                        labels: weekly.map(w => w.day),
                        datasets: [{
                            label: 'Calories',
                            data: weekly.map(w => w.calories),
                            borderColor: '#667eea',
                            backgroundColor: 'rgba(102, 126, 234, 0.1)',
                            fill: true,
                            tension: 0.4
                        }, {
                            label: 'Goal',
                            data: weekly.map(w => w.goal),
                            borderColor: '#ef4444',
                            borderDash: [5, 5],
                            fill: false
                        }]
                    }
                });
                
                // Display today's meals
                const mealsHtml = stats.meals.map(meal => `
                    <div class="meal-item">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <div style="font-size: 18px;">${meal.emoji} ${meal.dish_name}</div>
                                <div style="font-size: 12px; color: #64748b;">${meal.meal_type} • ${new Date(meal.meal_time).toLocaleTimeString()}</div>
                                <div style="font-size: 12px;">P:${meal.protein}g C:${meal.carbs}g F:${meal.fat}g</div>
                            </div>
                            <div style="text-align: right;">
                                <div style="font-size: 20px; font-weight: 600;">${meal.calories} cal</div>
                                <i class="fas fa-trash" onclick="deleteMeal(${meal.id})" style="color: #ef4444; cursor: pointer; font-size: 14px;"></i>
                            </div>
                        </div>
                    </div>
                `).join('');
                
                document.getElementById('todaysMealsList').innerHTML = mealsHtml || '<div style="text-align: center; color: #64748b;">No meals logged today. Start by adding a meal!</div>';
                
            } catch (error) {
                console.error('Error loading dashboard:', error);
            }
        }

        // AI Analysis Functions
        async function analyzeText() {
            const food = document.getElementById('foodSearch').value;
            if (!food) {
                showToast('Please enter a food name', 'warning');
                return;
            }
            
            showToast('AI is analyzing your food...', 'info');
            
            try {
                const result = await apiCall('/api/analyze/text', {
                    method: 'POST',
                    body: JSON.stringify({ food, save_to_log: false })
                });
                
                // Show result in modal or form
                const confirmAdd = confirm(`${result.dish}\nCalories: ${result.calories}\nProtein: ${result.protein}g\nCarbs: ${result.carbs}g\nFat: ${result.fat}g\n\nAdd to log?`);
                if (confirmAdd) {
                    await addMealFromAI(result);
                }
            } catch (error) {
                showToast('Analysis failed', 'error');
            }
        }
        
        async function analyzePhoto(input) {
            const file = input.files[0];
            if (!file) return;
            
            const formData = new FormData();
            formData.append('image', file);
            formData.append('save_to_log', 'false');
            
            showToast('AI is analyzing your meal photo...', 'info');
            
            try {
                const response = await fetch('/api/analyze/image', {
                    method: 'POST',
                    headers: { 'Authorization': `Bearer ${token}` },
                    body: formData
                });
                const result = await response.json();
                
                // Show preview
                const reader = new FileReader();
                reader.onload = (e) => {
                    document.getElementById('previewImg').src = e.target.result;
                    document.getElementById('photoPreview').style.display = 'block';
                };
                reader.readAsDataURL(file);
                
                const confirmAdd = confirm(`${result.dish}\nCalories: ${result.calories}\nProtein: ${result.protein}g\nCarbs: ${result.carbs}g\nFat: ${result.fat}g\nConfidence: ${Math.round(result.confidence * 100)}%\n\nAdd to log?`);
                if (confirmAdd) {
                    await addMealFromAI(result);
                }
            } catch (error) {
                showToast('Photo analysis failed', 'error');
            }
        }
        
        async function addMealFromAI(mealData) {
            try {
                const meal = {
                    dish_name: mealData.dish,
                    calories: mealData.calories,
                    protein: mealData.protein,
                    carbs: mealData.carbs,
                    fat: mealData.fat,
                    meal_type: document.getElementById('mealType').value,
                    emoji: mealData.emoji || '🍽️'
                };
                
                await apiCall('/api/meals', {
                    method: 'POST',
                    body: JSON.stringify(meal)
                });
                
                showToast(`${meal.dish_name} added to your log!`, 'success');
                loadDashboard();
                document.getElementById('foodSearch').value = '';
                document.getElementById('photoPreview').style.display = 'none';
                document.getElementById('photoInput').value = '';
            } catch (error) {
                showToast('Failed to add meal', 'error');
            }
        }
        
        async function addManualMeal() {
            const meal = {
                dish_name: document.getElementById('manualDish').value,
                calories: parseInt(document.getElementById('manualCalories').value),
                protein: 0,
                carbs: 0,
                fat: 0,
                meal_type: document.getElementById('mealType').value,
                emoji: '🍽️'
            };
            
            if (!meal.dish_name || !meal.calories) {
                showToast('Please fill dish name and calories', 'warning');
                return;
            }
            
            try {
                await apiCall('/api/meals', {
                    method: 'POST',
                    body: JSON.stringify(meal)
                });
                
                showToast('Meal added successfully!', 'success');
                loadDashboard();
                document.getElementById('manualDish').value = '';
                document.getElementById('manualCalories').value = '';
            } catch (error) {
                showToast('Failed to add meal', 'error');
            }
        }
        
        async function deleteMeal(mealId) {
            if (!confirm('Delete this meal?')) return;
            
            try {
                await apiCall(`/api/meals/${mealId}`, { method: 'DELETE' });
                showToast('Meal deleted', 'success');
                loadDashboard();
            } catch (error) {
                showToast('Failed to delete', 'error');
            }
        }
        
        async function addWorkout() {
            const workout = {
                exercise_name: document.getElementById('exerciseName').value,
                duration_minutes: parseInt(document.getElementById('duration').value),
                calories_burned: parseInt(document.getElementById('caloriesBurned').value)
            };
            
            if (!workout.exercise_name || !workout.duration_minutes || !workout.calories_burned) {
                showToast('Please fill all fields', 'warning');
                return;
            }
            
            try {
                await apiCall('/api/workouts', {
                    method: 'POST',
                    body: JSON.stringify(workout)
                });
                
                showToast('Workout logged! Calories burned deducted from total.', 'success');
                loadDashboard();
                document.getElementById('exerciseName').value = '';
                document.getElementById('duration').value = '';
                document.getElementById('caloriesBurned').value = '';
            } catch (error) {
                showToast('Failed to log workout', 'error');
            }
        }
        
        // Navigation
        function showDashboard() {
            document.querySelectorAll('#dashboardView, #logMealView, #historyView, #workoutsView, #profileView').forEach(v => v.style.display = 'none');
            document.getElementById('dashboardView').style.display = 'block';
            loadDashboard();
        }
        
        function showLogMeal() {
            document.querySelectorAll('#dashboardView, #logMealView, #historyView, #workoutsView, #profileView').forEach(v => v.style.display = 'none');
            document.getElementById('logMealView').style.display = 'block';
        }
        
        async function showHistory() {
            document.querySelectorAll('#dashboardView, #logMealView, #historyView, #workoutsView, #profileView').forEach(v => v.style.display = 'none');
            document.getElementById('historyView').style.display = 'block';
            
            const meals = await apiCall('/api/meals');
            document.getElementById('historyList').innerHTML = meals.map(meal => `
                <div class="meal-item">
                    <div>${meal.emoji} ${meal.dish_name} - ${meal.calories} cal</div>
                    <div style="font-size: 12px; color: #64748b;">${new Date(meal.meal_time).toLocaleString()}</div>
                </div>
            `).join('');
        }
        
        function showWorkouts() {
            document.querySelectorAll('#dashboardView, #logMealView, #historyView, #workoutsView, #profileView').forEach(v => v.style.display = 'none');
            document.getElementById('workoutsView').style.display = 'block';
        }
        
        function showProfile() {
            // Implement profile view
            alert('Profile settings coming soon!');
        }
        
        function showToast(message, type = 'info') {
            const toast = document.createElement('div');
            toast.className = 'toast';
            toast.innerHTML = message;
            document.body.appendChild(toast);
            setTimeout(() => toast.remove(), 3000);
        }
        
        function showRegister() {
            document.getElementById('loginForm').style.display = 'none';
            document.getElementById('registerForm').style.display = 'block';
        }
        
        function showLogin() {
            document.getElementById('loginForm').style.display = 'block';
            document.getElementById('registerForm').style.display = 'none';
        }
        
        // Check for existing session
        const savedToken = localStorage.getItem('snapcal_token');
        const savedUser = localStorage.getItem('snapcal_user');
        if (savedToken && savedUser) {
            token = savedToken;
            currentUser = JSON.parse(savedUser);
            initApp();
        }
    </script>
</body>
</html>