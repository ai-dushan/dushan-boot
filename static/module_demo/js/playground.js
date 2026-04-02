/* Playground — 交互逻辑 v1 */

const API_BASE = '/admin-api/demo/playground';

document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('starter-grid');
    const btnRunAll = document.getElementById('btn-run-all');
    const statsBar = document.getElementById('stats-bar');

    // 单项运行按钮
    grid?.addEventListener('click', (e) => {
        const btn = e.target.closest('.btn-run');
        if (!btn) return;
        const key = btn.dataset.key;
        runSingleTest(key);
    });

    // 全量测试按钮
    btnRunAll?.addEventListener('click', () => {
        runAllTests();
    });

    async function runSingleTest(key) {
        const card = document.getElementById('card-' + key);
        const statusEl = document.getElementById('status-' + key);
        const resultEl = document.getElementById('result-' + key);
        const durationEl = document.getElementById('duration-' + key);
        const btn = card.querySelector('.btn-run');

        // 重置状态
        card.classList.remove('success', 'failed');
        card.classList.add('loading');
        statusEl.textContent = '';
        resultEl.textContent = '测试中...';
        durationEl.textContent = '—';
        btn.disabled = true;

        try {
            const resp = await fetch(API_BASE + '/test/' + key);
            const json = await resp.json();
            const data = json.data;

            card.classList.remove('loading');
            card.classList.add(data.success ? 'success' : 'failed');
            statusEl.textContent = data.success ? '✅' : '❌';
            durationEl.textContent = data.durationMs + 'ms';

            // 尝试格式化 JSON 结果
            try {
                const parsed = JSON.parse(data.result);
                resultEl.textContent = JSON.stringify(parsed, null, 2);
            } catch {
                resultEl.textContent = data.result;
            }
        } catch (err) {
            card.classList.remove('loading');
            card.classList.add('failed');
            statusEl.textContent = '❌';
            resultEl.textContent = '请求失败: ' + err.message;
        }

        btn.disabled = false;
        updateStats();
    }

    async function runAllTests() {
        btnRunAll.disabled = true;
        btnRunAll.textContent = '⏳ 测试中...';

        const cards = grid.querySelectorAll('.starter-card');
        for (const card of cards) {
            const key = card.dataset.key;
            await runSingleTest(key);
        }

        btnRunAll.disabled = false;
        btnRunAll.textContent = '▶ 全量测试';
        updateStats();
    }

    function updateStats() {
        const cards = grid.querySelectorAll('.starter-card');
        let pass = 0;
        let fail = 0;
        let pending = 0;

        cards.forEach((card) => {
            if (card.classList.contains('success')) pass++;
            else if (card.classList.contains('failed')) fail++;
            else pending++;
        });

        const total = pass + fail + pending;
        statsBar.textContent = pass + '/' + total + ' 通过'
            + (fail > 0 ? ' · ' + fail + ' 失败' : '')
            + (pending > 0 ? ' · ' + pending + ' 待测' : '');
    }
});
