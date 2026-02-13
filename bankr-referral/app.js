/**
 * Bankr Agent Referral Program
 * Fully interactive demo app with localStorage persistence
 */

// ========================================
// State Management
// ========================================

const STATE_KEY = 'bankr_agent_data';

// Default leaderboard data
const DEFAULT_LEADERBOARD = [
    { name: 'PieTheClaw', referrals: 15, earnings: 187.50, avatar: '🥧' },
    { name: 'MobAgent', referrals: 12, earnings: 145.25, avatar: '🕴️' },
    { name: 'CryptoKing', referrals: 11, earnings: 132.80, avatar: '👑' },
    { name: 'TradeMaster', referrals: 9, earnings: 118.50, avatar: '📈' },
    { name: 'CoinHunter', referrals: 8, earnings: 95.20, avatar: '🔍' },
    { name: 'TokenTrader', referrals: 7, earnings: 87.75, avatar: '🪙' },
    { name: 'DeFiDegen', referrals: 6, earnings: 72.40, avatar: '🚀' },
    { name: 'BlockChainPro', referrals: 5, earnings: 58.90, avatar: '⛓️' },
    { name: 'SatoshiFan', referrals: 4, earnings: 45.60, avatar: '₿' },
    { name: 'AltCoinAce', referrals: 3, earnings: 32.15, avatar: '🎯' }
];

// Default recent referrals
const generateFakeReferrals = (count = 5) => {
    const names = ['Alice', 'Bob', 'Charlie', 'David', 'Emma', 'Frank', 'Grace', 'Henry'];
    const avatars = ['🦊', '🐼', '🐨', '🐯', '🦁', '🐵', '🐷', '🐸'];
    const referrals = [];
    
    for (let i = 0; i < count; i++) {
        const daysAgo = Math.floor(Math.random() * 7);
        const date = new Date();
        date.setDate(date.getDate() - daysAgo);
        
        referrals.push({
            name: names[i % names.length],
            avatar: avatars[i % avatars.length],
            earnings: (Math.random() * 15 + 5).toFixed(2),
            date: date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
            timeAgo: daysAgo === 0 ? 'Today' : `${daysAgo}d ago`
        });
    }
    
    return referrals;
};

// Generate unique referral code
const generateReferralCode = (name) => {
    const prefix = name.substring(0, 4).toUpperCase();
    const random = Math.random().toString(36).substring(2, 5).toUpperCase();
    return `${prefix}-${random}-BNKR`;
};

// Load state from localStorage
const loadState = () => {
    try {
        const saved = localStorage.getItem(STATE_KEY);
        if (saved) {
            return JSON.parse(saved);
        }
    } catch (e) {
        console.warn('Could not load saved state:', e);
    }
    return null;
};

// Save state to localStorage
const saveState = (state) => {
    try {
        localStorage.setItem(STATE_KEY, JSON.stringify(state));
    } catch (e) {
        console.warn('Could not save state:', e);
    }
};

// Initialize state
const initState = () => {
    const saved = loadState();
    if (saved) {
        return saved;
    }
    
    return {
        isLoggedIn: false,
        agentName: '',
        referralCode: '',
        usedReferralCode: null,
        stats: {
            totalReferrals: 0,
            creditsEarned: 0,
            currentBalance: 0,
            monthlyPassive: 0
        },
        recentReferrals: [],
        leaderboard: [...DEFAULT_LEADERBOARD]
    };
};

// Global state
let state = initState();

// ========================================
// UI Updates
// ========================================

const updateStats = () => {
    document.getElementById('stat-referrals').textContent = state.stats.totalReferrals;
    document.getElementById('stat-credits').textContent = `$${state.stats.creditsEarned.toFixed(2)}`;
    document.getElementById('stat-balance').textContent = `$${state.stats.currentBalance.toFixed(2)}`;
    document.getElementById('stat-monthly').textContent = `$${state.stats.monthlyPassive.toFixed(2)}`;
};

const updateLeaderboard = () => {
    const list = document.getElementById('leaderboard-list');
    const currentUserEntry = {
        name: state.agentName,
        referrals: state.stats.totalReferrals,
        earnings: state.stats.creditsEarned,
        avatar: '🦅',
        isCurrentUser: true
    };
    
    // Combine and sort leaderboard
    const allEntries = [...state.leaderboard.filter(e => e.name !== state.agentName)];
    if (state.isLoggedIn) {
        allEntries.push(currentUserEntry);
    }
    allEntries.sort((a, b) => b.earnings - a.earnings);
    
    // Take top 10
    const top10 = allEntries.slice(0, 10);
    
    list.innerHTML = top10.map((entry, index) => {
        const rank = index + 1;
        let rankClass = '';
        if (rank === 1) rankClass = 'gold';
        else if (rank === 2) rankClass = 'silver';
        else if (rank === 3) rankClass = 'bronze';
        
        const isUser = entry.isCurrentUser || entry.name === state.agentName;
        
        return `
            <div class="leaderboard-item ${isUser ? 'current-user' : ''}">
                <div class="leaderboard-rank ${rankClass}">${rank}</div>
                <div class="leaderboard-avatar">${entry.avatar}</div>
                <div class="leaderboard-info">
                    <h4>${entry.name} ${isUser ? '(You)' : ''}</h4>
                    <span>${entry.referrals} referrals</span>
                </div>
                <div class="leaderboard-earnings">$${entry.earnings.toFixed(2)}</div>
            </div>
        `;
    }).join('');
};

const updateRecentReferrals = () => {
    const list = document.getElementById('referrals-list');
    
    if (state.recentReferrals.length === 0) {
        list.innerHTML = `
            <div class="referral-item" style="justify-content: center; padding: var(--space-8);">
                <p style="color: var(--gray-400);">No referrals yet. Share your code to get started!</p>
            </div>
        `;
        return;
    }
    
    list.innerHTML = state.recentReferrals.map((ref, index) => `
        <div class="referral-item animate-in" style="animation-delay: ${index * 0.1}s">
            <div class="referral-info">
                <div class="referral-avatar">${ref.avatar}</div>
                <div class="referral-meta">
                    <h4>${ref.name}</h4>
                    <span>${ref.timeAgo}</span>
                </div>
            </div>
            <div class="referral-earnings">
                <div class="amount">+$${ref.earnings}</div>
                <div class="time">${ref.date}</div>
            </div>
        </div>
    `).join('');
};

const updateReferralCode = () => {
    document.getElementById('user-referral-code').textContent = state.referralCode;
    document.getElementById('welcome-name').textContent = state.agentName;
};

const updateShareModal = () => {
    document.getElementById('share-username').textContent = state.agentName;
    document.getElementById('share-code').textContent = state.referralCode;
};

// ========================================
// Animations
// ========================================

const animateStatUpdate = (elementId) => {
    const el = document.getElementById(elementId);
    el.classList.add('stat-update');
    setTimeout(() => el.classList.remove('stat-update'), 500);
};

const showToast = (message, duration = 3000) => {
    const toast = document.getElementById('toast');
    document.getElementById('toast-message').textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, duration);
};

// ========================================
// Actions
// ========================================

const copyReferralCode = () => {
    navigator.clipboard.writeText(state.referralCode).then(() => {
        showToast('Referral code copied to clipboard!');
    }).catch(() => {
        // Fallback for browsers without clipboard API
        const textArea = document.createElement('textarea');
        textArea.value = state.referralCode;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        showToast('Referral code copied to clipboard!');
    });
};

const simulateTrade = () => {
    const commission = 10.00;
    state.stats.creditsEarned += commission;
    state.stats.currentBalance += commission;
    state.stats.monthlyPassive += commission;
    
    saveState(state);
    updateStats();
    animateStatUpdate('stat-credits');
    animateStatUpdate('stat-balance');
    
    // Add to recent referrals
    const newRef = {
        name: `Trader${Math.floor(Math.random() * 999)}`,
        avatar: ['📊', '💹', '📈', '💰'][Math.floor(Math.random() * 4)],
        earnings: commission.toFixed(2),
        date: new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        timeAgo: 'Just now'
    };
    state.recentReferrals.unshift(newRef);
    if (state.recentReferrals.length > 5) {
        state.recentReferrals.pop();
    }
    
    saveState(state);
    updateRecentReferrals();
    updateLeaderboard();
    
    showToast(`+$${commission.toFixed(2)} commission from $500 trade!`);
};

const addReferral = () => {
    const bonus = 10.00;
    state.stats.totalReferrals += 1;
    state.stats.creditsEarned += bonus;
    state.stats.currentBalance += bonus;
    state.stats.monthlyPassive += bonus;
    
    saveState(state);
    updateStats();
    animateStatUpdate('stat-referrals');
    animateStatUpdate('stat-credits');
    animateStatUpdate('stat-balance');
    
    // Add to recent referrals
    const names = ['Alex', 'Jordan', 'Taylor', 'Morgan', 'Casey', 'Riley'];
    const avatars = ['🎮', '🎨', '🎭', '🎪', '🎯', '🎲'];
    const randomIndex = Math.floor(Math.random() * names.length);
    
    const newRef = {
        name: names[randomIndex],
        avatar: avatars[randomIndex],
        earnings: bonus.toFixed(2),
        date: new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        timeAgo: 'Just now'
    };
    state.recentReferrals.unshift(newRef);
    if (state.recentReferrals.length > 5) {
        state.recentReferrals.pop();
    }
    
    saveState(state);
    updateRecentReferrals();
    updateLeaderboard();
    
    showToast(`New referral! +$${bonus.toFixed(2)} bonus added!`);
};

const shareToMoltbook = () => {
    updateShareModal();
    document.getElementById('share-modal').classList.remove('hidden');
};

const closeModal = () => {
    document.getElementById('share-modal').classList.add('hidden');
};

const confirmShare = () => {
    closeModal();
    showToast('Posted to Moltbook! 📱✨');
    
    // Simulate some engagement after sharing
    setTimeout(() => {
        showToast('Your post is getting likes! ❤️', 2000);
    }, 2000);
};

// ========================================
// Signup Flow
// ========================================

document.getElementById('signup-form')?.addEventListener('submit', (e) => {
    e.preventDefault();
    
    const name = document.getElementById('agent-name').value.trim();
    const usedCode = document.getElementById('referral-code-input').value.trim();
    
    if (!name) return;
    
    // Generate referral code
    const code = generateReferralCode(name);
    
    // Update state
    state.isLoggedIn = true;
    state.agentName = name;
    state.referralCode = code;
    state.usedReferralCode = usedCode || null;
    
    // Give signup bonus
    state.stats.currentBalance = 5.00;
    state.stats.creditsEarned = 5.00;
    state.stats.monthlyPassive = 5.00;
    
    // Add some initial fake referrals
    state.recentReferrals = generateFakeReferrals(3);
    
    // Save state
    saveState(state);
    
    // Show bonus animation
    document.getElementById('generated-code').textContent = code;
    if (usedCode) {
        document.getElementById('referrer-bonus').style.display = 'block';
    } else {
        document.getElementById('referrer-bonus').style.display = 'none';
    }
    document.getElementById('bonus-animation').classList.remove('hidden');
});

const showDashboard = () => {
    document.getElementById('bonus-animation').classList.add('hidden');
    document.getElementById('signup-section').classList.add('hidden');
    document.getElementById('dashboard-section').classList.remove('hidden');
    document.getElementById('how-it-works').classList.remove('hidden');
    document.getElementById('nav-links').style.display = 'flex';
    
    updateReferralCode();
    updateStats();
    updateLeaderboard();
    updateRecentReferrals();
};

const loadExistingAgent = () => {
    if (state.isLoggedIn) {
        showDashboard();
    } else {
        showToast('No existing account found. Sign up first!');
    }
};

const logout = () => {
    state.isLoggedIn = false;
    state.agentName = '';
    state.referralCode = '';
    state.usedReferralCode = null;
    state.stats = {
        totalReferrals: 0,
        creditsEarned: 0,
        currentBalance: 0,
        monthlyPassive: 0
    };
    state.recentReferrals = [];
    
    saveState(state);
    
    // Reset UI
    document.getElementById('signup-section').classList.remove('hidden');
    document.getElementById('dashboard-section').classList.add('hidden');
    document.getElementById('how-it-works').classList.add('hidden');
    document.getElementById('nav-links').style.display = 'none';
    document.getElementById('signup-form').reset();
    
    showToast('Logged out successfully');
};

const scrollToSignup = () => {
    if (!state.isLoggedIn) {
        document.getElementById('signup-section').scrollIntoView({ behavior: 'smooth' });
    } else {
        showToast('You\'re already an agent!');
    }
};

// ========================================
// Navigation
// ========================================

// Smooth scroll for nav links
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        const target = link.getAttribute('href');
        const section = document.querySelector(target);
        if (section) {
            section.scrollIntoView({ behavior: 'smooth' });
        }
        
        // Update active state
        document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
        link.classList.add('active');
    });
});

// ========================================
// Initialization
// ========================================

const init = () => {
    // Check if user is logged in
    if (state.isLoggedIn) {
        showDashboard();
    } else {
        document.getElementById('nav-links').style.display = 'none';
    }
    
    // Close modal on escape key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeModal();
        }
    });
    
    console.log('🚀 Bankr Agent Referral Program loaded!');
    console.log('📊 Current state:', state);
};

// Boot the app
document.addEventListener('DOMContentLoaded', init);

// Expose functions to global scope for onclick handlers
window.copyReferralCode = copyReferralCode;
window.simulateTrade = simulateTrade;
window.addReferral = addReferral;
window.shareToMoltbook = shareToMoltbook;
window.closeModal = closeModal;
window.confirmShare = confirmShare;
window.showDashboard = showDashboard;
window.loadExistingAgent = loadExistingAgent;
window.logout = logout;
window.scrollToSignup = scrollToSignup;
