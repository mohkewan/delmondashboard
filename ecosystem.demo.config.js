/**
 * PM2 Ecosystem Configuration for Delmon AI Assistant - Demo Version
 * إعداد PM2 للنسخة التجريبية من مساعد دلمون الذكي
 */

module.exports = {
  apps: [
    {
      name: 'delmon-ai-demo',
      script: 'demo_app.py',
      interpreter: 'python3',
      cwd: '/home/user/webapp',
      instances: 1,
      exec_mode: 'fork',
      
      // Environment variables
      env: {
        FLASK_ENV: 'development',
        FLASK_APP: 'demo_app.py',
        PYTHONPATH: '/home/user/webapp',
        PORT: 5000,
        DEMO_MODE: 'true'
      },
      
      // Logging
      log_file: './logs/delmon-ai-demo.log',
      out_file: './logs/delmon-ai-demo-out.log',
      error_file: './logs/delmon-ai-demo-error.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      
      // Performance monitoring
      monitoring: true,
      pmx: true,
      
      // Restart policy
      autorestart: true,
      watch: false,
      max_memory_restart: '512M',
      restart_delay: 2000,
      
      // Advanced settings
      merge_logs: true,
      combine_logs: true,
      kill_timeout: 3000,
      listen_timeout: 5000,
    }
  ]
};