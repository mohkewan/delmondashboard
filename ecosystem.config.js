/**
 * PM2 Ecosystem Configuration for Delmon AI Assistant
 * نظام إدارة العمليات لمساعد دلمون الذكي
 */

module.exports = {
  apps: [
    {
      name: 'delmon-ai-assistant',
      script: 'app.py',
      interpreter: 'python3',
      cwd: '/home/user/webapp',
      instances: 1,
      exec_mode: 'fork',
      
      // Environment variables
      env: {
        FLASK_ENV: 'production',
        FLASK_APP: 'app.py',
        PYTHONPATH: '/home/user/webapp',
        PORT: 5000,
      },
      
      // Development environment
      env_development: {
        FLASK_ENV: 'development',
        FLASK_DEBUG: 'true',
        PORT: 5000,
      },
      
      // Production environment
      env_production: {
        FLASK_ENV: 'production',
        FLASK_DEBUG: 'false',
        PORT: 5000,
      },
      
      // Logging
      log_file: './logs/delmon-ai.log',
      out_file: './logs/delmon-ai-out.log',
      error_file: './logs/delmon-ai-error.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      
      // Performance monitoring
      monitoring: true,
      pmx: true,
      
      // Restart policy
      autorestart: true,
      watch: false,
      max_memory_restart: '1G',
      restart_delay: 4000,
      
      // Health monitoring
      health_check_grace_period: 10000,
      
      // Advanced settings
      node_args: [],
      args: [],
      
      // Cluster settings (if needed)
      merge_logs: true,
      combine_logs: true,
      
      // Source code management
      source_map_support: false,
      
      // Performance optimizations
      kill_timeout: 5000,
      listen_timeout: 8000,
      
      // Additional PM2+ features
      instance_var: 'INSTANCE_ID',
      
      // Custom startup script information
      startup_script: true,
    }
  ],

  /**
   * Deployment configuration for different environments
   */
  deploy: {
    production: {
      user: 'root',
      host: 'delmon-server',
      ref: 'origin/main',
      repo: 'git@github.com:delmonteam/ai-assistant.git',
      path: '/var/www/delmon-ai',
      'pre-deploy-local': '',
      'post-deploy': 'pip install -r requirements.txt && pm2 reload ecosystem.config.js --env production',
      'pre-setup': ''
    },
    
    development: {
      user: 'developer',
      host: 'dev-server',
      ref: 'origin/develop',
      repo: 'git@github.com:delmonteam/ai-assistant.git',
      path: '/var/www/delmon-ai-dev',
      'post-deploy': 'pip install -r requirements.txt && pm2 reload ecosystem.config.js --env development'
    }
  }
};