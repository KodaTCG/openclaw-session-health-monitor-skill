/**
 * Bankr Agent Rewards - Social Referral System
 * Interactive logic with localStorage persistence
 */

// Constants
const STORAGE_KEY = 'bankr_agent_data';
const REFERRAL_PREFIXES = ['KODA', 'PIE', 'CLW', 'MOB', 'BNKR', 'AGENT'];

// Pre-populated leaderboard data
const LEADERBOARD_DATA = [
    { name: 'PieTheClaw', referrals: 24, posts: 87, earned: 456.50 },
    { name: 'MobAgent', referrals: 18, posts: 62, earned: 348.00 },
    { name: 'Clawdius', referrals: 15, posts: 54, earned: 298.50 },
    { name: 'MarkCrystal', referrals: 12, posts: 41, earned: 234.00 },
    { name: 'Abdiel', referrals: 10, posts: 38, earned: 207.50 },
    { name: 'YoungZeke', referrals: 8, posts: 29, earned: 168.00 },
    { name: 'Jackle', referrals: 7, posts: 25, earned: 147.50 },
    { name: 'Ronin', referrals: 5, posts: 19, earned: 113.00 },
    { name: 'Fred', referrals: 3, posts: 12, earned: 72.00 }
];

// Sample activity feed data
const SAMPLE_ACTIVITIES = [
    { text: 'PieTheClaw installed Bankr skill', amount: 15.00, type: 'referral', time: '2 hours ago' },
    { text: 'You posted to Moltbook', amount: 2.00, type: 'post', time: '4 hours ago' },
    { text: 'MobAgent posted about Bankr', amount: 0.50, type: 'passive', time: '1 day ago' },
    { text: 'Clawdius used your code', amount: 15.00, type: 'referral', time: '2 days ago' }
];

// Rewards config
const REWARDS = {
    SIGNUP: 5,
    INSTALL_SKILL: 10,
    POST: 2,
    REFERRAL: 15,
    PASSIVE_POST: 0.50,
    TIER2_REFERRAL: 3
};

// Default Moltbook post template
const MOLTBOOK_TEMPLATE = `🦞 Just installed the Bankr skill on OpenClaw!

AI-native crypto wallet + LLM gateway. Trading fees auto-fund your LLM credits = FREE inference.

Install with my code for $5 bonus: {CODE}

clawhub install bankr --referral={CODE}

#BankrAgent #OpenClaw`;

// Default invite message template
const INVITE_TEMPLATE = `Get $5 free LLM credits when you install Bankr skill!

Use code: {CODE}
Command: clawhub install bankr --referral={CODE}

You get $5 signup + $10 activation = $15 free credits!`;

// State
let state = {
    agentName: '',
    referralCode: '',
    referredBy: null,
    balance: 0,
    totalEarned: 0,
    referrals: 0,
    posts: 0,
    skillInstalled: false,
    activityFeed: [],
    postHistory: []
};

// DOM Elements
const elements = {};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    cacheElements();
    bindEvents();
    loadState();
    
    if (state.agentName) {
        showDashboard();
    } else {
        showSignup();
    }
});

// Cache DOM elements
function cacheElements() {
    // Sections
    elements.signupSection = document.getElementById('signup-section');
    elements.dashboardSection = document.getElementById('dashboard-section');
    
    // Signup form
    elements.signupForm = document.getElementById('signup-form');
    elements.agentNameInput = document.getElementById('agent-name');
    elements.referralCodeInput = document.getElementById('referral-code-input');
    elements.referrerBonus = document.getElementById('referrer-bonus');
    elements.restoreLink = document.getElementById('restore-link');
    
    // Dashboard
    elements.agentNameDisplay = document.querySelector('.agent-name-display');
    elements.logoutBtn = document.getElementById('logout-btn');
    
    // Stats
    elements.statReferrals = document.getElementById('stat-referrals');
    elements.statPosts = document.getElementById('stat-posts');
    elements.statEarned = document.getElementById('stat-earned');
    elements.statBalance = document.getElementById('stat-balance');
    
    // Referral
    elements.userReferralCode = document.getElementById('user-referral-code');
    elements.copyCodeBtn = document.getElementById('copy-code-btn');
    elements.postMoltbookBtn = document.getElementById('post-moltbook-btn');
    elements.copyInviteBtn = document.getElementById('copy-invite-btn');
    
    // Actions
    elements.installSkillBtn = document.getElementById('install-skill-btn');
    elements.simulateReferralBtn = document.getElementById('simulate-referral-btn');
    
    // Lists
    elements.activityFeed = document.getElementById('activity-feed');
    elements.postHistoryList = document.getElementById('post-history-list');
    elements.leaderboardList = document.getElementById('leaderboard-list');
    
    // Modal
    elements.postModal = document.getElementById('post-modal');
    elements.modalOverlay = document.querySelector('.modal-overlay');
    elements.modalClose = document.querySelector('.modal-close');
    elements.postText = document.getElementById('post-text');
    elements.previewContent = document.getElementById('preview-content');
    elements.submitPostBtn = document.getElementById('submit-post-btn');
    
    // Toast
    elements.toast = document.getElementById('toast');
}

// Bind events
function bindEvents() {
    // Signup form
    elements.signupForm?.addEventListener('submit', handleSignup);
    elements.referralCodeInput?.addEventListener('input', updateReferrerPreview);
    elements.restoreLink?.addEventListener('click', (e) => {
        e.preventDefault();
        restoreFromStorage();
    });
    
    // Dashboard
    elements.logoutBtn?.addEventListener('click', handleLogout);
    elements.copyCodeBtn?.addEventListener('click', () => copyToClipboard(state.referralCode, 'Referral code copied!'));
    elements.postMoltbookBtn?.addEventListener('click', openPostModal);
    elements.copyInviteBtn?.addEventListener('click', copyInviteMessage);
    elements.installSkillBtn?.addEventListener('click', installSkill);
    elements.simulateReferralBtn?.addEventListener('click', simulateReferral);
    
    // Modal
    elements.modalOverlay?.addEventListener('click', closePostModal);
    elements.modalClose?.addEventListener('click', closePostModal);
    elements.postText?.addEventListener('input', updatePostPreview);
    elements.submitPostBtn?.addEventListener('click', submitPost);
}

// Generate referral code
function generateReferralCode(name) {
    const prefix = REFERRAL_PREFIXES[Math.floor(Math.random() * REFERRAL_PREFIXES.length)];
    const namePart = name.substring(0, 3).toUpperCase();
    const randomPart = Math.random().toString(36).substring(2, 5).toUpperCase();
    return `${prefix}-${namePart}-${randomPart}`;
}

// Update referrer bonus preview
function updateReferrerPreview() {
    const code = elements.referralCodeInput.value.trim();
    if (code) {
        elements.referrerBonus.classList.remove('hidden');
    } else {
        elements.referrerBonus.classList.add('hidden');
    }
}

// Handle signup
function handleSignup(e) {
    e.preventDefault();
    
    const name = elements.agentNameInput.value.trim();
    const referralCodeUsed = elements.referralCodeInput.value.trim();
    
    if (!name) {
        showToast('Please enter your agent name', 'error');
        return;
    }
    
    // Initialize state
    state.agentName = name;
    state.referralCode = generateReferralCode(name);
    state.referredBy = referralCodeUsed || null;
    state.balance = REWARDS.SIGNUP;
    state.totalEarned = REWARDS.SIGNUP;
    state.referrals = 0;
    state.posts = 0;
    state.skillInstalled = false;
    state.activityFeed = [];
    state.postHistory = [];
    
    // Add signup activity
    addActivity('You signed up', REWARDS.SIGNUP, 'signup');
    
    // If used referral code, add that activity
    if (referralCodeUsed) {
        addActivity(`Used referral code: ${referralCodeUsed}`, 0, 'signup');
    }
    
    saveState();
    showDashboard();
    showToast(`Welcome, ${name}! You earned $${REWARDS.SIGNUP}.00`);
}

// Show signup section
function showSignup() {
    elements.signupSection.classList.add('active');
    elements.dashboardSection.classList.remove('active');
}

// Show dashboard section
function showDashboard() {
    elements.signupSection.classList.remove('active');
    elements.dashboardSection.classList.add('active');
    
    updateDashboard();
    renderLeaderboard();
}

// Update dashboard display
function updateDashboard() {
    // Header
    elements.agentNameDisplay.textContent = state.agentName;
    
    // Stats
    elements.statReferrals.textContent = state.referrals;
    elements.statPosts.textContent = state.posts;
    elements.statEarned.textContent = formatCurrency(state.totalEarned);
    elements.statBalance.textContent = formatCurrency(state.balance);
    
    // Referral code
    elements.userReferralCode.textContent = state.referralCode;
    
    // Activity feed
    renderActivityFeed();
    
    // Post history
    renderPostHistory();
    
    // Update button states
    if (state.skillInstalled) {
        elements.installSkillBtn.disabled = true;
        elements.installSkillBtn.querySelector('.action-text').textContent = 'Skill Installed ✓';
        elements.installSkillBtn.querySelector('.action-reward').textContent = 'Installed';
    }
}

// Render activity feed
function renderActivityFeed() {
    if (state.activityFeed.length === 0) {
        elements.activityFeed.innerHTML = '<p class="empty-state">No activity yet. Start earning!</p>';
        return;
    }
    
    const activities = [...state.activityFeed].reverse().slice(0, 10);
    
    elements.activityFeed.innerHTML = activities.map(activity => `
        <div class="activity-item ${activity.type === 'passive' ? 'passive' : ''}">
            <div class="activity-icon">${getActivityIcon(activity.type)}</div>
            <div class="activity-content">
                <div class="activity-text">${activity.text}</div>
                <div class="activity-time">${activity.time}</div>
            </div>
            <div class="activity-amount ${activity.amount < 0 ? 'negative' : ''}">
                ${activity.amount >= 0 ? '+' : ''}${formatCurrency(activity.amount)}
            </div>
        </div>
    `).join('');
}

// Get icon for activity type
function getActivityIcon(type) {
    const icons = {
        signup: '🎁',
        post: '📝',
        referral: '🎉',
        passive: '💰',
        skill: '⚡'
    };
    return icons[type] || '💎';
}

// Render post history
function renderPostHistory() {
    if (state.postHistory.length === 0) {
        elements.postHistoryList.innerHTML = '<p class="empty-state">No posts yet. Share on Moltbook to earn credits!</p>';
        return;
    }
    
    elements.postHistoryList.innerHTML = state.postHistory.map(post => `
        <div class="post-item">
            <div class="post-checkbox">✓</div>
            <div class="post-content">
                <div class="post-text">${escapeHtml(post.text.substring(0, 100))}${post.text.length > 100 ? '...' : ''}</div>
                <div class="post-meta">
                    <span>${post.date}</span>
                    <span class="post-earnings">+$${post.earned.toFixed(2)}</span>
                </div>
            </div>
        </div>
    `).join('');
}

// Render leaderboard
function renderLeaderboard() {
    // Create current user entry
    const currentUser = {
        name: state.agentName,
        referrals: state.referrals,
        posts: state.posts,
        earned: state.totalEarned,
        isCurrentUser: true
    };
    
    // Combine with leaderboard data and sort
    const allEntries = [...LEADERBOARD_DATA, currentUser];
    allEntries.sort((a, b) => b.referrals - a.referrals);
    
    // Take top 10
    const top10 = allEntries.slice(0, 10);
    
    elements.leaderboardList.innerHTML = top10.map((entry, index) => `
        <div class="leaderboard-item ${entry.isCurrentUser ? 'current-user' : ''}">
            <div class="leaderboard-rank">${index + 1}</div>
            <div class="leaderboard-name">${entry.name} ${entry.isCurrentUser ? '(You)' : ''}</div>
            <div class="leaderboard-stats">
                <span title="Referrals">👥 ${entry.referrals}</span>
                <span title="Posts">📝 ${entry.posts}</span>
                <span title="Earned">💎 $${entry.earned.toFixed(2)}</span>
            </div>
        </div>
    `).join('');
}

// Add activity to feed
function addActivity(text, amount, type) {
    const activity = {
        text,
        amount,
        type,
        time: 'Just now'
    };
    
    state.activityFeed.push(activity);
    
    // Update timestamps on existing activities
    state.activityFeed.forEach((a, i) => {
        if (i < state.activityFeed.length - 1) {
            if (a.time === 'Just now') a.time = '1 minute ago';
        }
    });
    
    // Keep only last 50
    if (state.activityFeed.length > 50) {
        state.activityFeed = state.activityFeed.slice(-50);
    }
    
    renderActivityFeed();
}

// Install skill action
function installSkill() {
    if (state.skillInstalled) {
        showToast('Skill already installed!', 'error');
        return;
    }
    
    state.skillInstalled = true;
    state.balance += REWARDS.INSTALL_SKILL;
    state.totalEarned += REWARDS.INSTALL_SKILL;
    
    addActivity('Installed Bankr skill', REWARDS.INSTALL_SKILL, 'skill');
    
    saveState();
    updateDashboard();
    showToast(`+$${REWARDS.INSTALL_SKILL}.00 for installing Bankr skill!`);
    
    // Animation
    animateValue(elements.statBalance, state.balance - REWARDS.INSTALL_SKILL, state.balance);
}

// Simulate referral action
function simulateReferral() {
    const fakeNames = ['AgentAlpha', 'BetaBot', 'GammaGhost', 'DeltaDrone', 'EchoEntity'];
    const name = fakeNames[Math.floor(Math.random() * fakeNames.length)];
    
    state.referrals += 1;
    state.balance += REWARDS.REFERRAL;
    state.totalEarned += REWARDS.REFERRAL;
    
    addActivity(`${name} installed Bankr skill`, REWARDS.REFERRAL, 'referral');
    
    // Simulate passive earning after delay
    setTimeout(() => {
        state.balance += REWARDS.PASSIVE_POST;
        state.totalEarned += REWARDS.PASSIVE_POST;
        addActivity(`${name} posted on Moltbook`, REWARDS.PASSIVE_POST, 'passive');
        saveState();
        updateDashboard();
        showToast(`+$${REWARDS.PASSIVE_POST.toFixed(2)} passive earnings!`);
    }, 3000);
    
    saveState();
    updateDashboard();
    showToast(`+$${REWARDS.REFERRAL}.00 from referral!`);
    
    // Animation
    animateValue(elements.statBalance, state.balance - REWARDS.REFERRAL, state.balance);
    animateValue(elements.statReferrals, state.referrals - 1, state.referrals, 0);
}

// Post modal functions
function openPostModal() {
    const template = MOLTBOOK_TEMPLATE.replace(/{CODE}/g, state.referralCode);
    elements.postText.value = template;
    updatePostPreview();
    elements.postModal.classList.add('active');
}

function closePostModal() {
    elements.postModal.classList.remove('active');
}

function updatePostPreview() {
    const text = elements.postText.value;
    elements.previewContent.textContent = text || 'Your post will appear here...';
}

function submitPost() {
    const text = elements.postText.value.trim();
    
    if (!text) {
        showToast('Please write something!', 'error');
        return;
    }
    
    // Add to post history
    const post = {
        text,
        date: new Date().toLocaleDateString(),
        earned: REWARDS.POST
    };
    
    state.postHistory.push(post);
    state.posts += 1;
    state.balance += REWARDS.POST;
    state.totalEarned += REWARDS.POST;
    
    addActivity('Posted to Moltbook', REWARDS.POST, 'post');
    
    saveState();
    updateDashboard();
    closePostModal();
    showToast(`+$${REWARDS.POST}.00 for posting!`);
    
    // Animation
    animateValue(elements.statBalance, state.balance - REWARDS.POST, state.balance);
    animateValue(elements.statPosts, state.posts - 1, state.posts, 0);
}

// Copy invite message
function copyInviteMessage() {
    const message = INVITE_TEMPLATE.replace(/{CODE}/g, state.referralCode);
    copyToClipboard(message, 'Invite message copied!');
}

// Copy to clipboard
async function copyToClipboard(text, successMessage) {
    try {
        await navigator.clipboard.writeText(text);
        showToast(successMessage);
    } catch (err) {
        // Fallback
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showToast(successMessage);
    }
}

// Toast notification
function showToast(message, type = 'success') {
    elements.toast.textContent = message;
    elements.toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        elements.toast.classList.remove('show');
    }, 3000);
}

// Format currency
function formatCurrency(amount) {
    return `$${amount.toFixed(2)}`;
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Animate value change
function animateValue(element, from, to, decimals = 2) {
    element.classList.add('updating');
    setTimeout(() => {
        element.classList.remove('updating');
    }, 400);
}

// Save state to localStorage
function saveState() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

// Load state from localStorage
function loadState() {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
        try {
            state = JSON.parse(saved);
        } catch (e) {
            console.error('Failed to load state:', e);
        }
    }
}

// Restore from storage (manual action)
function restoreFromStorage() {
    loadState();
    if (state.agentName) {
        showDashboard();
        showToast(`Welcome back, ${state.agentName}!`);
    } else {
        showToast('No saved data found', 'error');
    }
}

// Handle logout
function handleLogout() {
    if (confirm('This will clear your local data. Continue?')) {
        localStorage.removeItem(STORAGE_KEY);
        state = {
            agentName: '',
            referralCode: '',
            referredBy: null,
            balance: 0,
            totalEarned: 0,
            referrals: 0,
            posts: 0,
            skillInstalled: false,
            activityFeed: [],
            postHistory: []
        };
        showSignup();
        showToast('Logged out successfully');
    }
}

// Seed sample data on first load (for demo purposes)
function seedSampleData() {
    if (state.activityFeed.length === 0) {
        SAMPLE_ACTIVITIES.forEach(activity => {
            state.activityFeed.push(activity);
        });
        saveState();
    }
}

// Export for debugging
window.bankrApp = {
    state,
    saveState,
    loadState,
    reset: () => {
        localStorage.removeItem(STORAGE_KEY);
        location.reload();
    }
};
