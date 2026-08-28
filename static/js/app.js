/**
 * DermaScan AI — Client-side Controller & UI Interactions
 * Author: Shubham Ugale
 */

document.addEventListener('DOMContentLoaded', () => {
    // Application State
    const state = {
        currentImage: null,        // File object or DataURL
        currentSourceType: null,   // 'file' | 'webcam' | 'sample'
        sampleName: null,
        currentResult: null,
        webcamStream: null,
        activeFacingMode: 'user',
        history: JSON.parse(localStorage.getItem('dermascan_history') || '[]'),
        diseaseData: null
    };

    // DOM Elements Cache
    const elements = {
        // Theme
        themeToggleBtn: document.getElementById('btn-theme-toggle'),
        htmlRoot: document.documentElement,

        // Tabs
        tabBtns: document.querySelectorAll('.tab-btn'),
        tabViews: document.querySelectorAll('.tab-view'),

        // Upload
        dropZone: document.getElementById('drop-zone'),
        fileInput: document.getElementById('file-input'),
        dropPrompt: document.getElementById('drop-prompt'),
        previewViewport: document.getElementById('preview-viewport'),
        imagePreview: document.getElementById('image-preview'),
        btnClearImage: document.getElementById('btn-clear-image'),
        btnBrowse: document.getElementById('btn-browse'),
        scannerLaser: document.getElementById('scanner-laser'),
        imageMetaText: document.getElementById('image-meta-text'),

        // Webcam
        webcamVideo: document.getElementById('webcam-video'),
        webcamCanvas: document.getElementById('webcam-canvas'),
        btnStartCamera: document.getElementById('btn-start-camera'),
        btnCaptureCamera: document.getElementById('btn-capture-camera'),
        btnSwitchCamera: document.getElementById('btn-switch-camera'),

        // Samples
        sampleCards: document.querySelectorAll('.sample-card'),

        // Action
        btnPredict: document.getElementById('btn-predict'),

        // Result States
        stateEmpty: document.getElementById('state-empty'),
        stateLoading: document.getElementById('state-loading'),
        stateResult: document.getElementById('state-result'),

        // Result Components
        diagnosisBanner: document.getElementById('diagnosis-banner'),
        diagnosisBadge: document.getElementById('diagnosis-badge'),
        resCategory: document.getElementById('res-category'),
        resDiseaseName: document.getElementById('res-disease-name'),
        resOverview: document.getElementById('res-overview'),
        gaugeFill: document.getElementById('gauge-fill'),
        resConfidence: document.getElementById('res-confidence'),
        resSeverityPill: document.getElementById('res-severity-pill'),
        resSeverityText: document.getElementById('res-severity-text'),
        probList: document.getElementById('prob-list'),
        resSymptomsList: document.getElementById('res-symptoms-list'),
        resPrecautionsList: document.getElementById('res-precautions-list'),
        resDoctorAlert: document.getElementById('res-doctor-alert'),
        resClinicalAdvice: document.getElementById('res-clinical-advice'),
        btnPrintReport: document.getElementById('btn-print-report'),
        btnExportPdf: document.getElementById('btn-export-pdf'),
        btnSaveScan: document.getElementById('btn-save-scan'),

        // History
        historyFeed: document.getElementById('history-feed'),
        historyCount: document.getElementById('history-count'),
        btnClearHistory: document.getElementById('btn-clear-history'),

        // Modals
        modalEncyclopedia: document.getElementById('modal-encyclopedia'),
        modalArchitecture: document.getElementById('modal-architecture'),
        btnEncyclopedia: document.getElementById('btn-encyclopedia'),
        btnArchitecture: document.getElementById('btn-architecture'),
        btnCloseEncyclopedia: document.getElementById('btn-close-encyclopedia'),
        btnCloseArchitecture: document.getElementById('btn-close-architecture'),
        encyclopediaContent: document.getElementById('encyclopedia-content'),

        // Print Report Container
        printDate: document.getElementById('print-date'),
        printDisease: document.getElementById('print-disease'),
        printConfidence: document.getElementById('print-confidence'),
        printDesc: document.getElementById('print-desc'),
        printProbabilities: document.getElementById('print-probabilities'),
        printPrecautions: document.getElementById('print-precautions')
    };

    // =========================================================================
    // 1. Theme Management (Dark / Light)
    // =========================================================================
    const savedTheme = localStorage.getItem('dermascan_theme') || 'dark';
    elements.htmlRoot.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);

    elements.themeToggleBtn.addEventListener('click', () => {
        const current = elements.htmlRoot.getAttribute('data-theme');
        const nextTheme = current === 'dark' ? 'light' : 'dark';
        elements.htmlRoot.setAttribute('data-theme', nextTheme);
        localStorage.setItem('dermascan_theme', nextTheme);
        updateThemeIcon(nextTheme);
    });

    function updateThemeIcon(theme) {
        const icon = elements.themeToggleBtn.querySelector('i');
        if (theme === 'dark') {
            icon.className = 'fa-solid fa-moon';
        } else {
            icon.className = 'fa-solid fa-sun';
        }
    }

    // =========================================================================
    // 2. Tab Navigation
    // =========================================================================
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetMode = btn.getAttribute('data-mode');
            
            elements.tabBtns.forEach(b => b.classList.remove('active'));
            elements.tabViews.forEach(v => v.classList.remove('active'));

            btn.classList.add('active');
            const targetView = document.getElementById(`view-${targetMode}`);
            if (targetView) targetView.classList.add('active');

            // Handle webcam stop if moving away
            if (targetMode !== 'webcam' && state.webcamStream) {
                stopWebcam();
            }
        });
    });

    // =========================================================================
    // 3. File Upload & Drag & Drop Handling
    // =========================================================================
    elements.btnBrowse.addEventListener('click', (e) => {
        e.stopPropagation();
        elements.fileInput.click();
    });

    elements.dropZone.addEventListener('click', () => {
        if (!state.currentImage) {
            elements.fileInput.click();
        }
    });

    elements.fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files[0]) {
            handleSelectedFile(e.target.files[0]);
        }
    });

    // Drag-and-drop events
    ['dragenter', 'dragover'].forEach(eventName => {
        elements.dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            elements.dropZone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        elements.dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            elements.dropZone.classList.remove('dragover');
        });
    });

    elements.dropZone.addEventListener('drop', (e) => {
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            handleSelectedFile(e.dataTransfer.files[0]);
        }
    });

    function handleSelectedFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please select a valid image file (JPG, PNG, WEBP).');
            return;
        }

        state.currentImage = file;
        state.currentSourceType = 'file';
        state.sampleName = null;

        const reader = new FileReader();
        reader.onload = (e) => {
            displayPreview(e.target.result, `${file.name} (${(file.size / 1024).toFixed(1)} KB)`);
        };
        reader.readAsDataURL(file);
    }

    function displayPreview(src, metaText) {
        elements.imagePreview.src = src;
        elements.dropPrompt.classList.add('hidden');
        elements.previewViewport.classList.remove('hidden');
        elements.imageMetaText.textContent = metaText || 'Image loaded';
        elements.btnPredict.removeAttribute('disabled');
    }

    elements.btnClearImage.addEventListener('click', (e) => {
        e.stopPropagation();
        clearSelectedImage();
    });

    function clearSelectedImage() {
        state.currentImage = null;
        state.currentSourceType = null;
        state.sampleName = null;
        elements.fileInput.value = '';
        elements.imagePreview.src = '';
        elements.dropPrompt.classList.remove('hidden');
        elements.previewViewport.classList.add('hidden');
        elements.btnPredict.setAttribute('disabled', 'true');
    }

    // =========================================================================
    // 4. Live Webcam Controls
    // =========================================================================
    elements.btnStartCamera.addEventListener('click', startWebcam);
    elements.btnCaptureCamera.addEventListener('click', captureWebcamSnapshot);
    elements.btnSwitchCamera.addEventListener('click', toggleCameraFacingMode);

    async function startWebcam() {
        try {
            if (state.webcamStream) stopWebcam();

            const constraints = {
                video: {
                    facingMode: state.activeFacingMode,
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                },
                audio: false
            };

            state.webcamStream = await navigator.mediaDevices.getUserMedia(constraints);
            elements.webcamVideo.srcObject = state.webcamStream;
            
            elements.btnStartCamera.classList.add('hidden');
            elements.btnCaptureCamera.classList.remove('hidden');
            elements.btnSwitchCamera.classList.remove('hidden');
        } catch (err) {
            console.error('Webcam Access Error:', err);
            alert('Unable to access webcam. Please check browser camera permissions.');
        }
    }

    function stopWebcam() {
        if (state.webcamStream) {
            state.webcamStream.getTracks().forEach(track => track.stop());
            state.webcamStream = null;
            elements.webcamVideo.srcObject = null;
            elements.btnStartCamera.classList.remove('hidden');
            elements.btnCaptureCamera.classList.add('hidden');
            elements.btnSwitchCamera.classList.add('hidden');
        }
    }

    function toggleCameraFacingMode() {
        state.activeFacingMode = state.activeFacingMode === 'user' ? 'environment' : 'user';
        startWebcam();
    }

    function captureWebcamSnapshot() {
        const video = elements.webcamVideo;
        const canvas = elements.webcamCanvas;
        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;

        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        const dataUrl = canvas.toDataURL('image/jpeg', 0.95);
        state.currentImage = dataUrl;
        state.currentSourceType = 'webcam';
        state.sampleName = null;

        // Switch to upload tab to show preview
        document.querySelector('.tab-btn[data-mode="upload"]').click();
        displayPreview(dataUrl, `Live Camera Snapshot (${canvas.width}x${canvas.height})`);
        stopWebcam();
    }

    // =========================================================================
    // 5. 1-Click Test Samples
    // =========================================================================
    elements.sampleCards.forEach(card => {
        card.addEventListener('click', () => {
            const sample = card.getAttribute('data-sample');
            const imgSrc = card.querySelector('img').src;

            state.currentImage = imgSrc;
            state.currentSourceType = 'sample';
            state.sampleName = sample;

            // Switch to upload tab & show preview
            document.querySelector('.tab-btn[data-mode="upload"]').click();
            displayPreview(imgSrc, `Sample: ${sample.toUpperCase()} (Clinical Benchmark)`);

            // Execute instant prediction
            executePrediction();
        });
    });

    // =========================================================================
    // 6. Neural Prediction Execution (/predict)
    // =========================================================================
    elements.btnPredict.addEventListener('click', () => {
        executePrediction();
    });

    async function executePrediction() {
        if (!state.currentImage) return;

        // Set UI Loading State
        setLoadingState(true);

        try {
            let response;
            if (state.currentSourceType === 'file') {
                const formData = new FormData();
                formData.append('file', state.currentImage);
                response = await fetch('/predict', {
                    method: 'POST',
                    body: formData
                });
            } else if (state.currentSourceType === 'webcam') {
                response = await fetch('/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ image_base64: state.currentImage })
                });
            } else if (state.currentSourceType === 'sample') {
                response = await fetch('/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ sample_name: state.sampleName })
                });
            }

            const data = await response.json();

            if (!response.ok || data.error) {
                throw new Error(data.error || 'Server error processing prediction');
            }

            // Save active result
            state.currentResult = data;
            
            // Render Completed Dashboard
            renderResults(data);

            // Add to session history
            addToHistory(data, elements.imagePreview.src);

        } catch (error) {
            console.error('Prediction Error:', error);
            alert(`AI Analysis Failed: ${error.message}`);
            setLoadingState(false, true);
        }
    }

    function setLoadingState(isLoading, isError = false) {
        if (isLoading) {
            elements.scannerLaser.classList.add('scanning');
            elements.btnPredict.setAttribute('disabled', 'true');
            elements.stateEmpty.classList.add('hidden');
            elements.stateResult.classList.add('hidden');
            elements.stateLoading.classList.remove('hidden');
            elements.btnPrintReport.classList.add('hidden');
        } else {
            elements.scannerLaser.classList.remove('scanning');
            elements.btnPredict.removeAttribute('disabled');
            elements.stateLoading.classList.add('hidden');
            if (isError) {
                elements.stateEmpty.classList.remove('hidden');
            } else {
                elements.stateResult.classList.remove('hidden');
                elements.btnPrintReport.classList.remove('hidden');
            }
        }
    }

    // =========================================================================
    // 7. Result Dashboard Rendering
    // =========================================================================
    function renderResults(data) {
        setLoadingState(false);

        const meta = data.metadata || {};
        const themeColor = meta.theme_color || '#00f2fe';

        // 1. Primary Disease Info
        elements.resDiseaseName.textContent = data.top_disease;
        elements.resDiseaseName.style.color = themeColor;
        elements.resCategory.textContent = meta.category || 'Dermatological Condition';
        elements.resOverview.textContent = meta.overview || 'Analysis complete.';

        // 2. Confidence Gauge
        const confidence = data.confidence;
        elements.resConfidence.textContent = `${confidence.toFixed(1)}%`;
        
        // Circumference is 2 * PI * 42 = 263.89
        const circumference = 264;
        const offset = circumference - (circumference * confidence / 100);
        elements.gaugeFill.style.strokeDashoffset = offset;
        elements.gaugeFill.style.stroke = themeColor;

        // 3. Severity Pill
        elements.resSeverityText.textContent = meta.severity || 'Evaluation Needed';
        const sevDot = elements.resSeverityPill.querySelector('.sev-dot');
        sevDot.style.backgroundColor = themeColor;

        // 4. Probability Breakdown Bars
        elements.probList.innerHTML = '';
        if (data.breakdown && Array.isArray(data.breakdown)) {
            data.breakdown.forEach(item => {
                const row = document.createElement('div');
                row.className = 'prob-row';
                row.innerHTML = `
                    <div class="prob-meta">
                        <span class="prob-name">
                            <span class="prob-dot" style="background-color: ${item.color || '#00f2fe'};"></span>
                            ${item.class_name}
                        </span>
                        <span class="prob-pct" style="color: ${item.class_name === data.top_disease ? themeColor : 'inherit'};">
                            ${item.probability.toFixed(1)}%
                        </span>
                    </div>
                    <div class="prob-track">
                        <div class="prob-fill" style="background: ${item.color || '#00f2fe'}; width: 0%;"></div>
                    </div>
                `;
                elements.probList.appendChild(row);

                // Trigger width animation on next tick
                setTimeout(() => {
                    const fill = row.querySelector('.prob-fill');
                    if (fill) fill.style.width = `${Math.max(item.probability, 1.5)}%`;
                }, 50);
            });
        }

        // 5. Symptoms List
        elements.resSymptomsList.innerHTML = '';
        if (meta.symptoms && meta.symptoms.length > 0) {
            meta.symptoms.forEach(sym => {
                const li = document.createElement('li');
                li.textContent = sym;
                elements.resSymptomsList.appendChild(li);
            });
        }

        // 6. Precautions List
        elements.resPrecautionsList.innerHTML = '';
        if (meta.precautions && meta.precautions.length > 0) {
            meta.precautions.forEach(prec => {
                const li = document.createElement('li');
                li.textContent = prec;
                elements.resPrecautionsList.appendChild(li);
            });
        }

        // 7. Clinical Advice
        elements.resClinicalAdvice.textContent = meta.clinical_advice || 'Consult with a medical professional.';
    }

    // =========================================================================
    // 8. Session Scan History Management
    // =========================================================================
    renderHistoryFeed();

    function addToHistory(resultData, imageSrc) {
        const item = {
            id: 'scan_' + Date.now(),
            disease: resultData.top_disease,
            confidence: resultData.confidence,
            image: imageSrc,
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            data: resultData
        };

        state.history.unshift(item);
        if (state.history.length > 15) state.history.pop();

        try {
            // Store lightweight history without massive strings
            localStorage.setItem('dermascan_history', JSON.stringify(state.history.slice(0, 8)));
        } catch (e) {
            console.warn('LocalStorage quota reached for scan history');
        }

        renderHistoryFeed();
    }

    function renderHistoryFeed() {
        const count = state.history.length;
        elements.historyCount.textContent = `${count} ${count === 1 ? 'Scan' : 'Scans'}`;

        if (count === 0) {
            elements.historyFeed.innerHTML = `
                <div class="history-empty">
                    <p>No previous scans in this session. Completed scans will appear here for instant recall.</p>
                </div>
            `;
            return;
        }

        elements.historyFeed.innerHTML = '';
        state.history.forEach(item => {
            const card = document.createElement('div');
            card.className = 'history-item';
            card.innerHTML = `
                <img src="${item.image}" alt="${item.disease}">
                <div class="history-item-info">
                    <h5>${item.disease}</h5>
                    <span>${item.confidence.toFixed(1)}%</span>
                    <small>${item.timestamp}</small>
                </div>
            `;
            card.addEventListener('click', () => {
                displayPreview(item.image, `Recalled Scan: ${item.disease}`);
                state.currentResult = item.data;
                renderResults(item.data);
            });
            elements.historyFeed.appendChild(card);
        });
    }

    elements.btnClearHistory.addEventListener('click', () => {
        state.history = [];
        localStorage.removeItem('dermascan_history');
        renderHistoryFeed();
    });

    // =========================================================================
    // 9. Modals (Encyclopedia & Architecture)
    // =========================================================================
    elements.btnEncyclopedia.addEventListener('click', async () => {
        elements.modalEncyclopedia.showModal();
        if (!state.diseaseData) {
            try {
                const res = await fetch('/api/disease-info');
                state.diseaseData = await res.json();
                renderEncyclopedia(state.diseaseData);
            } catch (err) {
                elements.encyclopediaContent.innerHTML = '<p>Unable to load disease knowledge base.</p>';
            }
        }
    });

    elements.btnCloseEncyclopedia.addEventListener('click', () => {
        elements.modalEncyclopedia.close();
    });

    elements.btnArchitecture.addEventListener('click', () => {
        elements.modalArchitecture.showModal();
    });

    elements.btnCloseArchitecture.addEventListener('click', () => {
        elements.modalArchitecture.close();
    });

    // Close on backdrop click
    [elements.modalEncyclopedia, elements.modalArchitecture].forEach(modal => {
        modal.addEventListener('click', (e) => {
            const rect = modal.getBoundingClientRect();
            const isInDialog = (
                rect.top <= e.clientY &&
                e.clientY <= rect.top + rect.height &&
                rect.left <= e.clientX &&
                e.clientX <= rect.left + rect.width
            );
            if (!isInDialog) {
                modal.close();
            }
        });
    });

    function renderEncyclopedia(data) {
        elements.encyclopediaContent.innerHTML = '<div class="encyclopedia-grid"></div>';
        const grid = elements.encyclopediaContent.querySelector('.encyclopedia-grid');

        Object.keys(data).forEach(key => {
            const item = data[key];
            const card = document.createElement('div');
            card.className = 'enc-card';
            card.style.borderLeftColor = item.theme_color || '#00f2fe';
            card.innerHTML = `
                <h3>
                    <span>${key}</span>
                    <span class="enc-category">${item.category}</span>
                </h3>
                <p>${item.overview}</p>
                <div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 4px;">
                    <strong>Key Signs:</strong> ${item.symptoms.join(', ')}
                </div>
            `;
            grid.appendChild(card);
        });
    }

    // =========================================================================
    // 10. Printable Medical Report Generation
    // =========================================================================
    [elements.btnPrintReport, elements.btnExportPdf].forEach(btn => {
        if (btn) {
            btn.addEventListener('click', () => {
                if (!state.currentResult) return;
                generatePrintableReport(state.currentResult);
                window.print();
            });
        }
    });

    function generatePrintableReport(data) {
        elements.printDate.textContent = new Date().toLocaleString();
        elements.printDisease.textContent = data.top_disease;
        elements.printConfidence.textContent = `${data.confidence.toFixed(1)}%`;
        elements.printDesc.textContent = data.metadata.overview || '';

        // Probabilities
        elements.printProbabilities.innerHTML = '';
        if (data.breakdown) {
            const list = document.createElement('ul');
            list.style.listStyle = 'none';
            list.style.padding = '0';
            data.breakdown.forEach(item => {
                const li = document.createElement('li');
                li.style.display = 'flex';
                li.style.justifyContent = 'space-between';
                li.style.padding = '4px 0';
                li.style.borderBottom = '1px dotted #ccc';
                li.innerHTML = `<span>${item.class_name}</span> <strong>${item.probability.toFixed(1)}%</strong>`;
                list.appendChild(li);
            });
            elements.printProbabilities.appendChild(list);
        }

        // Precautions
        elements.printPrecautions.innerHTML = '';
        if (data.metadata && data.metadata.precautions) {
            const ul = document.createElement('ul');
            data.metadata.precautions.forEach(p => {
                const li = document.createElement('li');
                li.textContent = p;
                ul.appendChild(li);
            });
            elements.printPrecautions.appendChild(ul);
        }
    }
});
