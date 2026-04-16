/**
 * MBTI Agents Sandbox - 前端 JavaScript
 */

// MBTI 类型常量
const MBTI_TYPES = [
    'INTJ', 'INTP', 'ENTJ', 'ENTP',
    'INFJ', 'INFP', 'ENFJ', 'ENFP',
    'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ',
    'ISTP', 'ISFP', 'ESTP', 'ESFP'
];

// MBTI 颜色映射
const MBTI_COLORS = {
    'INTJ': '#1a1a2e', 'INTP': '#16213e', 'ENTJ': '#0f3460', 'ENTP': '#533483',
    'INFJ': '#e94560', 'INFP': '#ff6b6b', 'ENFJ': '#feca57', 'ENFP': '#ff9ff3',
    'ISTJ': '#54a0ff', 'ISFJ': '#5f27cd', 'ESTJ': '#00d2d3', 'ESFJ': '#1dd1a1',
    'ISTP': '#ff9f43', 'ISFP': '#ee5a24', 'ESTP': '#009432', 'ESFP': '#f368e0'
};

// 全局变量
let socket = null;
let discussionMessages = [];
let startTime = null;
let timerInterval = null;

/**
 * 初始化 MBTI 复选框网格
 */
function initMBTIGrid() {
    const grid = document.getElementById('mbtiGrid');
    MBTI_TYPES.forEach(mbti => {
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.id = `mbti-${mbti}`;
        checkbox.className = 'mbti-checkbox';
        checkbox.value = mbti;
        checkbox.checked = true;

        const label = document.createElement('label');
        label.htmlFor = `mbti-${mbti}`;
        label.className = 'mbti-label';
        label.textContent = mbti;

        grid.appendChild(checkbox);
        grid.appendChild(label);
    });
}

/**
 * 初始化 Socket.IO 连接
 */
function initSocket() {
    socket = io();

    socket.on('connect', () => {
        console.log('Connected to server');
    });

    socket.on('discussion_update', (data) => {
        handleDiscussionUpdate(data);
    });

    socket.on('discussion_complete', (data) => {
        handleDiscussionComplete(data);
    });

    socket.on('discussion_error', (data) => {
        handleDiscussionError(data);
    });

    socket.on('disconnect', () => {
        console.log('Disconnected from server');
    });
}

/**
 * 获取选中的 MBTI 类型
 */
function getSelectedMBTITypes() {
    const checkboxes = document.querySelectorAll('.mbti-checkbox:checked');
    return Array.from(checkboxes).map(cb => cb.value);
}

/**
 * 开始讨论
 */
async function startDiscussion() {
    const topic = document.getElementById('topic').value.trim();
    const rounds = parseInt(document.getElementById('rounds').value);
    const participants = getSelectedMBTITypes();
    const shuffleOrder = document.getElementById('shuffleOrder').checked;

    if (!topic) {
        alert('请输入讨论主题');
        return;
    }

    if (participants.length === 0) {
        alert('请至少选择一个参与者');
        return;
    }

    // 更新 UI
    updateStatus('active');
    document.getElementById('startBtn').style.display = 'none';
    document.getElementById('stopBtn').style.display = 'block';
    document.getElementById('messagesContainer').innerHTML = '';
    discussionMessages = [];

    // 显示进度条和统计信息
    document.getElementById('progressBar').style.display = 'block';
    document.getElementById('statsGrid').style.display = 'grid';

    // 开始计时器
    startTime = Date.now();
    timerInterval = setInterval(updateTimer, 1000);

    try {
        const response = await fetch('/api/start_discussion', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                topic,
                rounds,
                participants,
                shuffle_order: shuffleOrder
            })
        });

        if (!response.ok) {
            throw new Error('Failed to start discussion');
        }

        // 添加初始主题消息
        addMessage({
            speaker: 'Moderator',
            mbti_type: null,
            message: `讨论主题：${topic}`,
            round: 0
        });

    } catch (error) {
        console.error('Error starting discussion:', error);
        alert('开始讨论失败：' + error.message);
        resetUI();
    }
}

/**
 * 停止讨论
 */
async function stopDiscussion() {
    try {
        await fetch('/api/stop_discussion', { method: 'POST' });
        resetUI();
        updateStatus('idle');
    } catch (error) {
        console.error('Error stopping discussion:', error);
    }
}

/**
 * 处理讨论更新
 */
function handleDiscussionUpdate(data) {
    addMessage(data);
    updateProgress(data);
    updateStats();
}

/**
 * 处理讨论完成
 */
function handleDiscussionComplete(data) {
    resetUI();
    updateStatus('idle');

    // 显示完成消息
    addMessage({
        speaker: 'System',
        mbti_type: null,
        message: '讨论已完成！',
        round: data.rounds
    });
}

/**
 * 处理讨论错误
 */
function handleDiscussionError(data) {
    console.error('Discussion error:', data);
    alert('讨论过程中出现错误：' + data.message);
    resetUI();
    updateStatus('idle');
}

/**
 * 添加消息到容器
 */
function addMessage(data) {
    const container = document.getElementById('messagesContainer');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message';

    const borderColor = data.mbti_type ? MBTI_COLORS[data.mbti_type] : '#667eea';
    messageDiv.style.borderLeftColor = borderColor;

    const time = new Date().toLocaleTimeString();

    messageDiv.innerHTML = `
        <div class="message-header">
            <span class="speaker-name">${data.speaker}</span>
            ${data.mbti_type ? `<span class="speaker-mbti">${data.mbti_type}</span>` : ''}
        </div>
        <div class="message-content">${data.message}</div>
        <div class="message-meta">
            <span>第 ${data.round} 轮</span>
            <span>${time}</span>
        </div>
    `;

    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;

    discussionMessages.push(data);
}

/**
 * 更新进度条
 */
function updateProgress(data) {
    const totalMessages = data.total_expected || (data.round * data.participant_count);
    const currentMessage = discussionMessages.length;
    const progress = Math.min((currentMessage / totalMessages) * 100, 100);

    document.getElementById('progressFill').style.width = progress + '%';
}

/**
 * 更新统计信息
 */
function updateStats() {
    document.getElementById('statMessages').textContent = discussionMessages.length;

    const currentRound = discussionMessages.length > 0 ?
        discussionMessages[discussionMessages.length - 1].round : 0;
    document.getElementById('statRounds').textContent = currentRound;

    const participants = new Set(discussionMessages
        .filter(m => m.mbti_type)
        .map(m => m.mbti_type));
    document.getElementById('statParticipants').textContent = participants.size;
}

/**
 * 更新计时器
 */
function updateTimer() {
    if (startTime) {
        const elapsed = Math.floor((Date.now() - startTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('statTime').textContent =
            `${minutes}:${seconds.toString().padStart(2, '0')}`;
    }
}

/**
 * 更新状态徽章
 */
function updateStatus(status) {
    const badge = document.getElementById('statusBadge');
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');

    if (badge) {
        badge.className = 'status-badge status-' + status;
        badge.textContent = status === 'active' ? '讨论中' : '等待中';
    }

    if (statusDot) {
        statusDot.className = 'status-dot' + (status === 'active' ? ' active' : '');
    }

    if (statusText) {
        statusText.textContent = status === 'active' ? '讨论中' : '等待开始';
    }
}

/**
 * 重置 UI
 */
function resetUI() {
    document.getElementById('startBtn').style.display = 'block';
    document.getElementById('stopBtn').style.display = 'none';

    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
    startTime = null;
}

/**
 * 导出讨论
 */
function exportDiscussion(format) {
    if (discussionMessages.length === 0) {
        alert('没有可导出的讨论内容');
        return;
    }

    let content, filename, type;

    if (format === 'json') {
        content = JSON.stringify(discussionMessages, null, 2);
        filename = 'discussion.json';
        type = 'application/json';
    } else {
        content = discussionMessages.map(m => {
            const speaker = m.mbti_type ? `${m.speaker} (${m.mbti_type})` : m.speaker;
            return `[${speaker}]: ${m.message}`;
        }).join('\n\n');
        filename = 'discussion.txt';
        type = 'text/plain';
    }

    const blob = new Blob([content], { type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

/**
 * 页面加载完成后初始化
 */
window.addEventListener('DOMContentLoaded', () => {
    initMBTIGrid();
    initSocket();
});
