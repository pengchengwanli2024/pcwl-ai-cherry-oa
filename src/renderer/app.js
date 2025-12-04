// 全局状态
let currentPage = 'chat';
let systemInfo = null;

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initChat();
    initImageGenerator();
    initVideoGenerator();
    initDocumentAssistant();
    initSettings();
    checkBackendStatus();
    loadSystemInfo();
});

// 导航切换
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const page = item.dataset.page;
            switchPage(page);
            
            navItems.forEach(ni => ni.classList.remove('active'));
            item.classList.add('active');
        });
    });
}

function switchPage(page) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    const targetPage = document.getElementById(`page-${page}`);
    if (targetPage) {
        targetPage.classList.add('active');
        currentPage = page;
    }
}

// 后端状态检查
async function checkBackendStatus() {
    const indicator = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-text');
    
    try {
        const result = await window.electronAPI.apiRequest('GET', '/health');
        if (result.success) {
            indicator.classList.add('connected');
            statusText.textContent = '已连接';
        } else {
            throw new Error('连接失败');
        }
    } catch (error) {
        indicator.classList.add('error');
        statusText.textContent = '连接失败';
        setTimeout(checkBackendStatus, 3000);
    }
}

// 监听后端就绪
window.electronAPI.onBackendReady(() => {
    checkBackendStatus();
});

// 加载系统信息
async function loadSystemInfo() {
    systemInfo = await window.electronAPI.getSystemInfo();
    if (systemInfo) {
        const infoDiv = document.getElementById('systemInfo');
        if (infoDiv) {
            infoDiv.innerHTML = `
                <div><strong>平台:</strong> ${systemInfo.platform}</div>
                <div><strong>架构:</strong> ${systemInfo.arch}</div>
                <div><strong>CPU核心:</strong> ${systemInfo.cpus}</div>
                <div><strong>总内存:</strong> ${(systemInfo.totalMemory / 1024 / 1024 / 1024).toFixed(2)} GB</div>
                <div><strong>可用内存:</strong> ${(systemInfo.freeMemory / 1024 / 1024 / 1024).toFixed(2)} GB</div>
            `;
        }
    }
}

// 显示/隐藏加载遮罩
function showLoading(text = '处理中...') {
    const overlay = document.getElementById('loadingOverlay');
    const textEl = document.getElementById('loadingText');
    textEl.textContent = text;
    overlay.classList.add('active');
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    overlay.classList.remove('active');
}

// 聊天功能
function initChat() {
    const sendBtn = document.getElementById('sendChat');
    const input = document.getElementById('chatInput');
    const messagesDiv = document.getElementById('chatMessages');
    
    sendBtn.addEventListener('click', sendChatMessage);
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendChatMessage();
        }
    });

    async function sendChatMessage() {
        const prompt = input.value.trim();
        if (!prompt) return;

        // 显示用户消息
        addMessage('user', prompt);
        input.value = '';
        
        showLoading('AI正在思考...');
        
        try {
            const result = await window.electronAPI.apiRequest('POST', '/llm/chat', {
                prompt: prompt,
                model: document.getElementById('llmModel').value
            });

            hideLoading();

            if (result.success) {
                addMessage('assistant', result.data.response);
            } else {
                addMessage('assistant', `错误: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            addMessage('assistant', `错误: ${error.message}`);
        }
    }

    function addMessage(role, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        messageDiv.textContent = content;
        messagesDiv.appendChild(messageDiv);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
    }

    // 下载模型
    document.getElementById('downloadLLM').addEventListener('click', async () => {
        showLoading('正在下载模型...');
        try {
            const result = await window.electronAPI.apiRequest('POST', '/llm/download', {
                model: 'Qwen/Qwen2.5-1.5B-Instruct-GGUF'
            });
            hideLoading();
            if (result.success) {
                alert('模型下载成功！');
            } else {
                alert(`下载失败: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            alert(`错误: ${error.message}`);
        }
    });
}

// 图像生成功能
function initImageGenerator() {
    const generateBtn = document.getElementById('generateImage');
    const previewDiv = document.getElementById('imagePreview');
    const imageInput = document.getElementById('imageInput');

    generateBtn.addEventListener('click', async () => {
        const prompt = document.getElementById('imagePrompt').value.trim();
        if (!prompt) {
            alert('请输入提示词');
            return;
        }

        showLoading('正在生成图像...');

        const formData = {
            prompt: prompt,
            negative_prompt: document.getElementById('negativePrompt').value,
            width: parseInt(document.getElementById('imageWidth').value),
            height: parseInt(document.getElementById('imageHeight').value),
            num_inference_steps: parseInt(document.getElementById('imageSteps').value),
            guidance_scale: parseFloat(document.getElementById('imageGuidance').value),
            model: document.getElementById('sdModel').value
        };

        // 如果有参考图片，需要先上传
        if (imageInput.files.length > 0) {
            // 这里需要实现文件上传逻辑
            formData.image_path = imageInput.files[0].path;
        }

        try {
            const result = await window.electronAPI.apiRequest('POST', '/image/generate', formData);
            hideLoading();

            if (result.success) {
                const imageUrl = `data:image/png;base64,${result.data.image}`;
                previewDiv.innerHTML = `<img src="${imageUrl}" alt="Generated image">`;
            } else {
                alert(`生成失败: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            alert(`错误: ${error.message}`);
        }
    });

    // 下载模型
    document.getElementById('downloadSD').addEventListener('click', async () => {
        showLoading('正在下载模型...');
        try {
            const result = await window.electronAPI.apiRequest('POST', '/image/download', {
                model: document.getElementById('sdModel').value
            });
            hideLoading();
            if (result.success) {
                alert('模型下载成功！');
            } else {
                alert(`下载失败: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            alert(`错误: ${error.message}`);
        }
    });
}

// 视频生成功能
function initVideoGenerator() {
    const generateBtn = document.getElementById('generateVideo');
    const previewDiv = document.getElementById('videoPreview');
    const imageInput = document.getElementById('videoImageInput');
    const motionSlider = document.getElementById('motionBucket');
    const motionValue = document.getElementById('motionValue');

    motionSlider.addEventListener('input', (e) => {
        motionValue.textContent = e.target.value;
    });

    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            const reader = new FileReader();
            reader.onload = (event) => {
                const preview = document.getElementById('videoImagePreview');
                preview.innerHTML = `<img src="${event.target.result}" alt="Preview">`;
            };
            reader.readAsDataURL(e.target.files[0]);
        }
    });

    generateBtn.addEventListener('click', async () => {
        if (!imageInput.files.length) {
            alert('请先选择一张输入图片');
            return;
        }

        showLoading('正在生成视频（这可能需要几分钟）...');

        const formData = {
            image_path: imageInput.files[0].path,
            num_frames: parseInt(document.getElementById('videoFrames').value),
            motion_bucket_id: parseInt(motionSlider.value),
            model: document.getElementById('videoModel').value
        };

        try {
            const result = await window.electronAPI.apiRequest('POST', '/video/generate', formData);
            hideLoading();

            if (result.success) {
                const videoUrl = result.data.video_url;
                previewDiv.innerHTML = `<video controls src="${videoUrl}"></video>`;
            } else {
                alert(`生成失败: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            alert(`错误: ${error.message}`);
        }
    });

    // 下载模型
    document.getElementById('downloadVideo').addEventListener('click', async () => {
        showLoading('正在下载模型（可能很大，请耐心等待）...');
        try {
            const result = await window.electronAPI.apiRequest('POST', '/video/download', {
                model: document.getElementById('videoModel').value
            });
            hideLoading();
            if (result.success) {
                alert('模型下载成功！');
            } else {
                alert(`下载失败: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            alert(`错误: ${error.message}`);
        }
    });
}

// 文档助手功能
function initDocumentAssistant() {
    const uploadBtn = document.getElementById('uploadDocument');
    const sendBtn = document.getElementById('sendDocumentChat');
    const input = document.getElementById('documentChatInput');
    const messagesDiv = document.getElementById('documentChatMessages');
    const docInput = document.getElementById('documentInput');

    uploadBtn.addEventListener('click', async () => {
        if (!docInput.files.length) {
            alert('请选择PDF文件');
            return;
        }

        showLoading('正在索引文档...');

        try {
            // 这里需要实现文件上传
            const result = await window.electronAPI.apiRequest('POST', '/document/upload', {
                file_path: docInput.files[0].path
            });
            hideLoading();

            if (result.success) {
                alert('文档索引成功！');
                loadDocumentList();
            } else {
                alert(`索引失败: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            alert(`错误: ${error.message}`);
        }
    });

    sendBtn.addEventListener('click', async () => {
        const question = input.value.trim();
        if (!question) return;

        addDocumentMessage('user', question);
        input.value = '';

        showLoading('正在检索文档并生成回答...');

        try {
            const result = await window.electronAPI.apiRequest('POST', '/document/query', {
                question: question
            });
            hideLoading();

            if (result.success) {
                addDocumentMessage('assistant', result.data.response);
            } else {
                addDocumentMessage('assistant', `错误: ${result.error}`);
            }
        } catch (error) {
            hideLoading();
            addDocumentMessage('assistant', `错误: ${error.message}`);
        }
    });

    function addDocumentMessage(role, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        messageDiv.textContent = content;
        messagesDiv.appendChild(messageDiv);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
    }

    async function loadDocumentList() {
        try {
            const result = await window.electronAPI.apiRequest('GET', '/document/list');
            if (result.success) {
                const listDiv = document.getElementById('documentList');
                if (result.data.documents.length === 0) {
                    listDiv.innerHTML = '<p class="placeholder">暂无已索引的文档</p>';
                } else {
                    listDiv.innerHTML = result.data.documents.map(doc => 
                        `<div class="document-item">${doc.name}</div>`
                    ).join('');
                }
            }
        } catch (error) {
            console.error('加载文档列表失败:', error);
        }
    }

    loadDocumentList();
}

// 设置功能
function initSettings() {
    const selectPathBtn = document.getElementById('selectModelPath');
    
    selectPathBtn.addEventListener('click', async () => {
        const result = await window.electronAPI.selectFile({
            properties: ['openDirectory']
        });
        
        if (!result.canceled && result.filePaths.length > 0) {
            document.getElementById('modelPath').value = result.filePaths[0];
            // 保存设置
            await window.electronAPI.apiRequest('POST', '/settings/save', {
                model_path: result.filePaths[0]
            });
        }
    });
}
