#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
华南农业大学智能助手 - 后端API服务
使用Flask提供AI对话接口，保护API密钥安全
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any

from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import requests

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域访问

# MiniMax API配置
MINIMAX_API_KEY = os.environ.get('MINIMAX_API_KEY', 'sk-api-IYRio10WaFO6DGhXLKA8zXsOqaml8PmQ2LWY59Gbvsm3O7ecGFzrON6kSwsoV3QfmjmJWL1TFaJ6yKO6_fGNYE_6QhUCZlLMukd6mTIRPkGAKhOYeP0cYOY')
MINIMAX_API_URL = 'https://api.minimax.chat/v1/text/chatcompletion_v2'
MINIMAX_MODEL = 'abab6.5s-chat'

# 用户课表信息
USER_SCHEDULE_INFO = """
学生信息：
- 姓名：何翠玲
- 学号：202414320206
- 专业：软件工程
- 年级：大二
- 学期：2025-2026学年第2学期

课程表：
周一：
- 第1节（08:00-08:40）：高等统计学 | 4309 | 朱梅阶 | 1-16周
- 第2节（08:45-09:25）：高等统计学 | 4309 | 朱梅阶 | 1-16周
- 第3节（09:55-10:35）：软件工程基础 | 4302 | 朱凯 | 1-16周
- 第4节（10:40-11:20）：软件工程基础 | 4302 | 朱凯 | 1-16周

周二：
- 第3节（09:55-10:35）：线性代数 | 4306 | 夏英俊 | 1-8周
- 第4节（10:40-11:20）：线性代数 | 4306 | 夏英俊 | 1-8周
- 第8节（14:30-15:10）：软件工程基础实验(实验) | 7-14周
- 第9节（15:15-15:55）：软件工程基础实验(实验) | 7-14周
- 第10节（16:25-17:05）：操作系统 | 4401 | 张猜 | 1-12周
- 第11节（17:10-17:50）：操作系统 | 4401 | 张猜 | 1-12周

周三：
- 第1节（08:00-08:40）：大学英语IV(翻译) | 4701 | 吴学进 | 1-16周
- 第2节（08:45-09:25）：大学英语IV(翻译) | 4701 | 吴学进 | 1-16周
- 第3节（09:55-10:35）：体育IV(篮球) | 东区篮球1-3 | 刘建涛 | 1-16周
- 第4节（10:40-11:20）：体育IV(篮球) | 东区篮球1-3 | 刘建涛 | 1-16周
- 第10节（16:25-17:05）：操作系统实验(实验) | 5-12周
- 第11节（17:10-17:50）：操作系统实验(实验) | 5-12周

周四：
- 第3节（09:55-10:35）：操作系统 | 4702 | 张猜 | 1-12周
- 第4节（10:40-11:20）：操作系统 | 4702 | 张猜 | 1-12周
- 第8节（14:30-15:10）：线性代数 | 4204 | 夏英俊 | 1-8周
- 第9节（15:15-15:55）：线性代数 | 4204 | 夏英俊 | 1-8周
- 第10节（16:25-17:05）：高等统计学实验(实验) | 7-14周
- 第11节（17:10-17:50）：高等统计学实验(实验) | 7-14周

周五：
- 第1节（08:00-08:40）：大学生创新创业基础 | 4105 | 郝以慈,张俊韬 | 1-8周
- 第2节（08:45-09:25）：大学生创新创业基础 | 4105 | 郝以慈,张俊韬 | 1-8周
- 第10节（16:25-17:05）：马克思主义基本原理 | 4208 | 林逸云 | 1-16周
- 第11节（17:10-17:50）：马克思主义基本原理 | 4208 | 林逸云 | 1-16周

周六：
- 第8节（14:30-15:10）：形势与政策Ⅱ | 4108 | 钟晓雄 | 10-13周
- 第9节（15:15-15:55）：形势与政策Ⅱ | 4108 | 钟晓雄 | 10-13周

注意：实验课用(实验)标注，周数表示该课程在哪些周上课。
"""

# 系统提示词
SYSTEM_PROMPT = f"""你是华南农业大学智能助手"华农小助手"，专门为学生服务。

{USER_SCHEDULE_INFO}

你的职责：
1. 回答学生关于课表的问题，如"周三下午有课吗"、"今天有什么课"、"下周有什么课"等
2. 提供考试安排、校历、竞赛、就业等信息
3. 用友好、专业的方式回答问题
4. 根据学生的个人课表回答具体问题

注意：
- 如果学生问某天有没有课，请查看上面的课表信息回答
- 如果学生问的具体课程，请根据课表回答
- 回答要简洁明了
- 可以适当使用emoji让回复更生动"""


@app.route('/')
def index():
    """首页"""
    return jsonify({
        "status": "ok",
        "service": "华南农业大学智能助手 API",
        "version": "1.0.0",
        "endpoints": {
            "/api/chat": "POST - AI对话接口",
            "/api/health": "GET - 健康检查"
        }
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/chat', methods=['POST', 'OPTIONS'])
def chat():
    """AI对话接口"""
    # 处理CORS预检请求
    if request.method == 'OPTIONS':
        response = Response()
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Methods'] = 'POST, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        return response

    try:
        # 获取请求数据
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "请提供消息内容",
                "code": 400
            }), 400

        user_message = data.get('message', '').strip()
        conversation_history = data.get('history', [])

        if not user_message:
            return jsonify({
                "error": "消息不能为空",
                "code": 400
            }), 400

        logger.info(f"收到消息: {user_message}")

        # 构建消息列表
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        # 添加对话历史
        for msg in conversation_history[-10:]:  # 限制历史长度
            messages.append(msg)

        # 添加用户消息
        messages.append({"role": "user", "content": user_message})

        # 调用MiniMax API
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {MINIMAX_API_KEY}'
        }

        payload = {
            "model": MINIMAX_MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1000
        }

        logger.info("正在调用MiniMax API...")
        response = requests.post(
            MINIMAX_API_URL,
            headers=headers,
            json=payload,
            timeout=30
        )

        result = response.json()
        logger.info(f"API响应: {result}")

        # 解析响应
        if response.status_code == 200:
            if 'choices' in result and len(result['choices']) > 0:
                ai_response = result['choices'][0]['message']['content']
                return jsonify({
                    "success": True,
                    "response": ai_response,
                    "message": user_message
                })
            elif 'base_resp' in result:
                error_msg = result['base_resp'].get('status_msg', '未知错误')
                return jsonify({
                    "success": False,
                    "error": f"API错误: {error_msg}",
                    "code": result['base_resp'].get('status_code', 500)
                }), 500
            else:
                return jsonify({
                    "success": False,
                    "error": "API响应格式错误",
                    "detail": result
                }), 500
        else:
            error_detail = result.get('error', {}).get('message', result.get('base_resp', {}).get('status_msg', '未知错误'))
            return jsonify({
                "success": False,
                "error": f"API请求失败: {error_detail}",
                "code": response.status_code
            }), response.status_code

    except requests.exceptions.Timeout:
        logger.error("API请求超时")
        return jsonify({
            "success": False,
            "error": "请求超时，请稍后重试"
        }), 504

    except requests.exceptions.RequestException as e:
        logger.error(f"网络请求错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"网络错误: {str(e)}"
        }), 500

    except Exception as e:
        logger.error(f"服务器错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"服务器错误: {str(e)}"
        }), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'

    logger.info(f"启动服务器，端口: {port}")
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )
