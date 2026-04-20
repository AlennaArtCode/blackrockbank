// BlackRock Banco - Sovereign Logic
// Version 3.1 - Dual Role System (Client & Employee)

const elements = {
    // Main Sections
    landingView: document.getElementById('landing-view'),
    portalView: document.getElementById('portal-view'),
    appView: document.getElementById('app'),
    
    // Dashboards
    employeeDashboard: document.getElementById('employee-dashboard'),
    clientDashboard: document.getElementById('client-dashboard'),
    
    // Navigation
    btnEnterPortal: document.getElementById('enter-portal'),
    btnBackToLanding: document.getElementById('back-to-landing'),
    btnGoEmployee: document.getElementById('go-employee'),
    btnGoClient: document.getElementById('go-client'),
    btnLogout: document.getElementById('logout-btn'),
    headerSubtitle: document.getElementById('header-subtitle'),
    
    // Employee Elements
    clockInBtn: document.getElementById('clock-in'),
    clockOutBtn: document.getElementById('clock-out'),
    timerDisplay: document.getElementById('timer'),
    historyBody: document.getElementById('history-body'),
    totalHoursWeek: document.getElementById('total-hours-week'),
    progressBar: document.getElementById('progress-bar'),
};

let activeShift = null;
let shifts = [];
let timerInterval = null;

// Initialization
function init() {
    setupEventListeners();
    checkExistingSession();
}

function setupEventListeners() {
    // Landing Navigation
    if (elements.btnEnterPortal) {
        elements.btnEnterPortal.addEventListener('click', () => {
            elements.landingView.classList.add('hidden');
            elements.portalView.classList.remove('hidden');
        });
    }

    if (elements.btnBackToLanding) {
        elements.btnBackToLanding.addEventListener('click', () => {
            elements.portalView.classList.add('hidden');
            elements.landingView.classList.remove('hidden');
        });
    }

    // Role Selection
    if (elements.btnGoEmployee) elements.btnGoEmployee.addEventListener('click', () => switchRole('employee'));
    if (elements.btnGoClient) elements.btnGoClient.addEventListener('click', () => switchRole('client'));
    if (elements.btnLogout) elements.btnLogout.addEventListener('click', logout);
    
    // Employee Logic
    if (elements.clockInBtn) elements.clockInBtn.addEventListener('click', startShift);
    if (elements.clockOutBtn) elements.clockOutBtn.addEventListener('click', stopShift);
}

function checkExistingSession() {
    const storedRole = localStorage.getItem('br_habbo_current_role');
    if (storedRole) {
        elements.landingView.classList.add('hidden');
        switchRole(storedRole);
    }
}

function switchRole(role) {
    localStorage.setItem('br_habbo_current_role', role);
    
    elements.portalView.classList.add('hidden');
    elements.appView.classList.remove('hidden');
    
    // Reset views
    elements.employeeDashboard.classList.add('hidden');
    elements.clientDashboard.classList.add('hidden');
    
    const body = document.getElementById('body-role');
    
    if (role === 'employee') {
        body.className = ''; 
        elements.employeeDashboard.classList.remove('hidden');
        elements.headerSubtitle.textContent = 'OPERACIONES STAFF';
        initEmployeeDashboard();
    } else if (role === 'client') {
        body.className = 'theme-client';
        elements.clientDashboard.classList.remove('hidden');
        elements.headerSubtitle.textContent = 'BANCA PRIVADA';
    }
}

function logout() {
    if (timerInterval) clearInterval(timerInterval);
    localStorage.removeItem('br_habbo_current_role');
    location.reload();
}

// Employee Logic
function initEmployeeDashboard() {
    const storedShifts = localStorage.getItem('br_habbo_shifts');
    if (storedShifts) shifts = JSON.parse(storedShifts);

    const storedActiveShift = localStorage.getItem('br_habbo_active_shift');
    if (storedActiveShift) {
        activeShift = JSON.parse(storedActiveShift);
        startTimer();
    }
}

function startShift() {
    activeShift = { startTime: new Date().getTime(), date: new Date().toLocaleDateString() };
    localStorage.setItem('br_habbo_active_shift', JSON.stringify(activeShift));
    startTimer();
}

function stopShift() {
    if (!activeShift) return;
    const duration = new Date().getTime() - activeShift.startTime;
    shifts.unshift({ ...activeShift, duration });
    localStorage.setItem('br_habbo_shifts', JSON.stringify(shifts));
    localStorage.removeItem('br_habbo_active_shift');
    activeShift = null;
    clearInterval(timerInterval);
    location.reload();
}

function startTimer() {
    if (timerInterval) clearInterval(timerInterval);
    timerInterval = setInterval(() => {
        const diff = new Date().getTime() - activeShift.startTime;
        if (elements.timerDisplay) elements.timerDisplay.textContent = new Date(diff).toISOString().substr(11, 8);
    }, 1000);
}

init();
