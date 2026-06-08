/**
 * Voice Pack API - 管理后台前端逻辑
 */

// ============================================================
// 工具函数
// ============================================================

function getApiBase() {
    return window.location.origin;
}

async function apiFetch(url, options = {}) {
    const response = await fetch(url, {
        headers: {
            'Content-Type': 'application/json',
        },
        ...options,
    });
    return response.json();
}

function formatDate(dateStr) {
    if (!dateStr) return '-';
    const d = new Date(dateStr);
    return d.toLocaleString('zh-CN');
}

function renderTags(tags) {
    if (!tags || tags.length === 0) {
        return '<span style="color:#999;">-</span>';
    }
    return tags.map(t => `<span class="tag">${escapeHtml(t)}</span>`).join('');
}

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

// ============================================================
// 首页 - 语音列表
// ============================================================

let currentPage = 1;
const pageSize = 20;

async function loadVoices(page = 1) {
    currentPage = page;
    const offset = (page - 1) * pageSize;
    const base = getApiBase();

    try {
        const result = await apiFetch(`${base}/api/voices?limit=${pageSize}&offset=${offset}`);
        if (result.code !== 200) {
            showError('加载失败: ' + result.msg);
            return;
        }

        const data = result.data;
        const tbody = document.getElementById('voice-table-body');
        const paginationEl = document.getElementById('pagination');

        if (!data.items || data.items.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6">
                        <div class="empty-state">
                            <div class="icon">🎵</div>
                            <p>还没有语音，快去添加吧！</p>
                            <a href="/web/add" class="btn btn-primary">添加语音</a>
                        </div>
                    </td>
                </tr>
            `;
            paginationEl.innerHTML = '';
            return;
        }

        tbody.innerHTML = data.items.map(item => `
            <tr>
                <td><strong>#${item.id}</strong></td>
                <td><span class="tag tag-category">${escapeHtml(item.category || '未分类')}</span></td>
                <td>${renderTags(item.tags)}</td>
                <td>
                    <audio controls preload="none">
                        <source src="${item.file_url}" type="audio/mpeg">
                        您的浏览器不支持音频播放
                    </audio>
                </td>
                <td>${formatDate(item.created_at)}</td>
                <td>
                    <div class="actions">
                        <a href="/web/edit/${item.id}" class="btn btn-secondary btn-sm">编辑</a>
                        <button class="btn btn-danger btn-sm" onclick="deleteVoice(${item.id})">删除</button>
                    </div>
                </td>
            </tr>
        `).join('');

        // 分页
        const totalPages = Math.ceil(data.total / pageSize);
        paginationEl.innerHTML = `
            <button class="btn btn-secondary btn-sm" onclick="loadVoices(${currentPage - 1})" ${currentPage <= 1 ? 'disabled' : ''}>上一页</button>
            <span class="page-info">第 ${currentPage} / ${totalPages} 页 (共 ${data.total} 条)</span>
            <button class="btn btn-secondary btn-sm" onclick="loadVoices(${currentPage + 1})" ${currentPage >= totalPages ? 'disabled' : ''}>下一页</button>
        `;
    } catch (err) {
        showError('网络错误: ' + err.message);
    }
}

async function deleteVoice(id) {
    if (!confirm(`确定要删除语音 #${id} 吗？此操作不可恢复！`)) {
        return;
    }

    const base = getApiBase();
    try {
        const result = await apiFetch(`${base}/admin/delete/${id}`, { method: 'DELETE' });
        if (result.code === 200) {
            showSuccess('删除成功');
            loadVoices(currentPage);
        } else {
            showError('删除失败: ' + result.msg);
        }
    } catch (err) {
        showError('网络错误: ' + err.message);
    }
}

// ============================================================
// 添加页面
// ============================================================

async function submitAddForm(event) {
    event.preventDefault();

    const form = document.getElementById('add-form');
    const formData = new FormData(form);
    const base = getApiBase();

    try {
        const response = await fetch(`${base}/admin/upload`, {
            method: 'POST',
            body: formData,
        });
        const result = await response.json();

        if (result.code === 200) {
            showSuccess('上传成功！');
            setTimeout(() => {
                window.location.href = '/web';
            }, 1500);
        } else {
            showError('上传失败: ' + result.msg);
        }
    } catch (err) {
        showError('网络错误: ' + err.message);
    }
}

// ============================================================
// 编辑页面
// ============================================================

async function loadVoiceDetail(voiceId) {
    const base = getApiBase();
    try {
        const result = await apiFetch(`${base}/api/voice/${voiceId}`);
        if (result.code !== 200) {
            showError('加载失败: ' + result.msg);
            return;
        }

        const voice = result.data;
        document.getElementById('edit-category').value = voice.category || '';
        document.getElementById('edit-tags').value = (voice.tags || []).join(', ');
        document.getElementById('current-file').textContent = voice.file_url.split('/').pop();
        document.getElementById('audio-preview').innerHTML = `
            <audio controls preload="none">
                <source src="${voice.file_url}" type="audio/mpeg">
            </audio>
        `;
    } catch (err) {
        showError('网络错误: ' + err.message);
    }
}

async function submitEditForm(event) {
    event.preventDefault();

    const voiceId = document.getElementById('voice-id').value;
    const form = document.getElementById('edit-form');
    const formData = new FormData(form);
    const base = getApiBase();

    try {
        const response = await fetch(`${base}/admin/edit/${voiceId}`, {
            method: 'POST',
            body: formData,
        });
        const result = await response.json();

        if (result.code === 200) {
            showSuccess('更新成功！');
            setTimeout(() => {
                window.location.href = '/web';
            }, 1500);
        } else {
            showError('更新失败: ' + result.msg);
        }
    } catch (err) {
        showError('网络错误: ' + err.message);
    }
}

// ============================================================
// 消息提示
// ============================================================

function showMessage(type, msg) {
    const container = document.getElementById('message-container');
    if (!container) return;

    container.innerHTML = `<div class="alert alert-${type}">${escapeHtml(msg)}</div>`;
    setTimeout(() => {
        container.innerHTML = '';
    }, 5000);
}

function showSuccess(msg) {
    showMessage('success', msg);
}

function showError(msg) {
    showMessage('error', msg);
}

// ============================================================
// 页面初始化
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
    // 首页
    if (document.getElementById('voice-table-body')) {
        loadVoices(1);
    }

    // 添加页面
    const addForm = document.getElementById('add-form');
    if (addForm) {
        addForm.addEventListener('submit', submitAddForm);
    }

    // 编辑页面
    const editForm = document.getElementById('edit-form');
    if (editForm) {
        const voiceId = document.getElementById('voice-id')?.value;
        if (voiceId) {
            loadVoiceDetail(voiceId);
        }
        editForm.addEventListener('submit', submitEditForm);
    }
});