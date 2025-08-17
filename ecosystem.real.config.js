module.exports = {
  apps: [{
    name: 'delmon-ai-real',
    script: 'real_production_app.py',
    interpreter: 'python3',
    cwd: '/home/user/webapp',
    instances: 1,
    autorestart: true,
    watch: false,
    max_memory_restart: '1G',
    env: {
      NODE_ENV: 'production',
      PYTHONPATH: '/home/user/webapp',
      FLASK_ENV: 'production'
    },
    error_file: './logs/delmon-real-error.log',
    out_file: './logs/delmon-real-out.log',
    log_file: './logs/delmon-real-combined.log',
    time: true,
    merge_logs: true
  }]
};