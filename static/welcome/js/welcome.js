document.addEventListener('DOMContentLoaded', () => {
    const el = document.getElementById('typewriter-text');
    if (!el) return;

    const PHRASES = [
        "专注于极速开发的 FastAPI 原型基座",
        "DI 容器 · ORM · 事件总线 · 开箱即用",
        "模块化 Starter，按需加载",
        "从克隆到运行 < 5 分钟",
        "让你更专注于业务的底层基座"
    ];

    const TYPE_SPEED = 80;
    const DELETE_SPEED = 35;
    const PAUSE_AFTER_TYPE = 2200;
    const PAUSE_AFTER_DELETE = 400;

    let index = 0;
    let charPos = 0;
    let deleting = false;

    function tick() {
        const phrase = PHRASES[index];

        if (deleting) {
            charPos--;
            el.textContent = phrase.substring(0, charPos);
        } else {
            charPos++;
            el.textContent = phrase.substring(0, charPos);
        }

        let delay = deleting ? DELETE_SPEED : TYPE_SPEED;

        if (!deleting && charPos === phrase.length) {
            delay = PAUSE_AFTER_TYPE;
            deleting = true;
        } else if (deleting && charPos === 0) {
            deleting = false;
            index = (index + 1) % PHRASES.length;
            delay = PAUSE_AFTER_DELETE;
        }

        setTimeout(tick, delay);
    }

    setTimeout(tick, 600);
});
