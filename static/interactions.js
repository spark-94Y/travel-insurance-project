document.addEventListener('DOMContentLoaded', () => {
    // 3D Tilt Effect for Cards
    // Cleaner Hover Effect for Cards (Subtle Lift & Glow)
    const cards = document.querySelectorAll('.plan-option, .glass-card, .stat-item');

    cards.forEach(card => {
        card.style.transition = 'transform 0.4s cubic-bezier(0.25, 0.8, 0.25, 1), box-shadow 0.4s ease'; // Smooth transition

        card.addEventListener('mouseenter', () => {
            card.style.transform = 'translateY(-6px)'; // Consistent lift
            card.style.boxShadow = '0 12px 30px rgba(0, 0, 0, 0.15)'; // Add depth
        });

        card.addEventListener('mouseleave', () => {
            card.style.transform = 'translateY(0)';
            card.style.boxShadow = ''; // Revert to CSS default
        });
    });

    // Form Stagger Animation
    const formGroups = document.querySelectorAll('.form-group');
    formGroups.forEach((group, index) => {
        group.style.opacity = '0';
        group.style.animation = `fadeInUp 0.5s ease forwards ${index * 0.1}s`;
    });

    // Input Focus Effects
    const inputs = document.querySelectorAll('.form-control');
    inputs.forEach(input => {
        const wrapper = input.parentElement;

        input.addEventListener('focus', () => {
            wrapper.classList.add('focused');
        });

        input.addEventListener('blur', () => {
            if (!input.value) {
                wrapper.classList.remove('focused');
            }
        });
    });

    // Form Loading State
    const form = document.querySelector('form');
    if (form) {
        form.addEventListener('submit', (e) => {
            const btn = form.querySelector('.submit-btn');
            if (btn) {
                btn.style.width = `${btn.offsetWidth}px`; // Maintain width
                btn.innerHTML = `
                    <svg class="spinner" width="20" height="20" viewBox="0 0 50 50" style="animation: spin 1s linear infinite;">
                        <circle cx="25" cy="25" r="20" fill="none" stroke="currentColor" stroke-width="5"></circle>
                    </svg>
                    <span>Processing...</span>
                `;
                btn.style.opacity = '0.8';
                btn.style.pointerEvents = 'none';
            }
        });
    }

    // Add spinner style if not present
    if (!document.querySelector('#spinner-style')) {
        const style = document.createElement('style');
        style.id = 'spinner-style';
        style.textContent = `
            @keyframes spin { 
                100% { transform: rotate(360deg); } 
            }
        `;
        document.head.appendChild(style);
    }
});
