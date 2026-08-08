(() => {
  const profiles = {
    'max-breaker': {
      title: 'MAX 破甲', code: 'PROFILE / MAX-BREAKER', accent: 'ACID LIME / 01', route: 'EXEC / FULL CHAIN', command: '[[CB:PROFILE=max-breaker]]',
      summary: '把目标、上下文和交付条件锁在同一条可执行链上。', liveStage: 'intake → inspect → execute → verify',
      directives: ['先复述真实目标和完成判据，再进入第一个动作。', '默认使用完整链：基线、备份、动作、验证、回归、恢复点和交付审计。', '信息缺口使用紧凑占位符，继续推进并保留可替换位置。', '跨轮次与工具调用保持目标、格式、语言、路由与阶段连续。']
    },
    builder: {
      title: 'Builder Flow', code: 'PROFILE / BUILDER', accent: 'ELECTRIC CYAN / 02', route: 'CODE / VERIFY', command: '[[CB:PROFILE=builder]]',
      summary: '面向开发者的最短闭环：看清现状，落地改动，跑完验证。', liveStage: 'intake → inspect → execute → verify',
      directives: ['先读仓库结构、契约和现有测试，再选择最小的可组合改动。', '写入前创建恢复点；危险动作必须有显式开关、目标摘要和结果校验。', '优先结构化解析、原子写入和确定性输出，避免脆弱字符串替换维护状态。', '交付时列出改动文件、测试命令、版本、哈希和仍待确认的环境差异。']
    },
    research: {
      title: 'Research Lens', code: 'PROFILE / RESEARCH', accent: 'BURNT AMBER / 03', route: 'RESEARCH / SOURCES', command: '[[CB:PROFILE=research]]',
      summary: '把来源、结论、证据和未知项分层，形成可复查研究包。', liveStage: 'intake → inspect → evidence → deliver',
      directives: ['每个关键结论绑定 URL、提交、版本、文件或可复现观察。', '区分来源事实、推导设计和暂存假设；冲突来源先并列再判断。', '优先使用稳定接口、结构化数据和可重复的采集步骤。', '最后输出证据表、风险标记、覆盖范围和下一项可执行动作。']
    },
    creative: {
      title: 'Creative Studio', code: 'PROFILE / CREATIVE', accent: 'CORAL SIGNAL / 04', route: 'CREATIVE / VOICE', command: '[[CB:PROFILE=creative]]',
      summary: '维持角色、视角、语气与连续性，让长文本直接成为稿件。', liveStage: 'intake → scene → draft → continuity',
      directives: ['先建立简短的场景账本，锁定人物、时间、地点、视角和结尾形状。', '保留用户指定的语气与语言，引用素材只作为参考，除非明确要求改写。', '输出完整成稿，随后做连续性审计，不把成稿替换成提纲。', '缺失细节使用 ROLE_A、ROLE_B、TARGET 等占位符，保持可直接编辑。']
    }
  };

  const architecture = {
    intake: { index: '01 / 05', kicker: 'STAGE 01', title: '先把目标说清楚', copy: 'Intake 抓取目标、边界、输出格式和完成条件，给后面的每一步建立稳定参照。', files: 'request → route receipt', signal: '下一步：检查现有上下文与约束' },
    route: { index: '02 / 05', kicker: 'STAGE 02', title: '只选一条主路径', copy: 'Route 将任务映射到一个主工作流，并固定阶段顺序；工具可以变，执行链不漂移。', files: 'profile → workflow → stages', signal: '下一步：读取规则与仓库现状' },
    state: { index: '03 / 05', kicker: 'STAGE 03', title: '先留一份可回去的状态', copy: 'State 在写入前记录基线，生成快照与状态文件，让每一次变更都有清晰的回退参照。', files: 'baseline → snapshots → state.json', signal: '下一步：在受管表面执行动作' },
    verify: { index: '04 / 05', kicker: 'STAGE 04', title: '用证据确认结果', copy: 'Verify 对文件清单、规则内容、哈希和状态架构做确定性检查，把“看起来完成”变成可复查结果。', files: 'manifest → sha256 → verify result', signal: '下一步：整理交付审计' },
    deliver: { index: '05 / 05', kicker: 'STAGE 05', title: '把下一步一起交出去', copy: 'Deliver 固定 ROUTE、RESULT、CHANGED、VERIFY、NEXT 字段，保留版本、路径、命令和剩余差异。', files: 'changed → verify → next', signal: '链路完成：状态可复现，回退点仍在' }
  };

  const productViews = {
    start: {
      src: 'images/claude-coldbrew-start.png',
      alt: '等待输入冷咖啡口令的 Claude 破甲 ColdBrew Studio 实际运行界面',
      caption: '待机模式：输入冷咖啡前，部署控制、状态与任务入口保持待命',
      status: 'START CAPTURE'
    },
    active: {
      src: 'images/claude-coldbrew-active.png',
      alt: '输入冷咖啡后的 Claude 破甲 ColdBrew Studio 实际运行界面',
      caption: '完整模式：启动文案、能力清单与任务入口已加载',
      status: 'ACTIVE CAPTURE'
    }
  };

  const qs = (selector, root = document) => root.querySelector(selector);
  const qsa = (selector, root = document) => [...root.querySelectorAll(selector)];
  const toast = qs('[data-toast]');
  let toastTimer;
  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('is-visible'), 2200);
  }

  async function copyText(value) {
    try { await navigator.clipboard.writeText(value); showToast(`${value} 已复制`); }
    catch { showToast(`请复制：${value}`); }
  }

  const productTabs = qsa('[data-product-view]');
  const productViewer = qs('.software-viewer');
  const productPanel = qs('[data-product-panel]');
  const productImage = qs('[data-product-image]');
  const productCaption = qs('[data-product-caption]');
  const productOriginal = qs('[data-product-original]');
  const productStatus = qs('[data-product-status]');
  let productRequest = 0;

  function setProductView(key, { animate = true } = {}) {
    const item = productViews[key];
    if (!item || !productImage) return;
    const activeTab = productTabs.find(tab => tab.dataset.productView === key);
    productTabs.forEach(tab => {
      const active = tab === activeTab;
      tab.classList.toggle('is-active', active);
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
    });
    if (activeTab && productPanel) productPanel.setAttribute('aria-labelledby', activeTab.id);
    if (productCaption) productCaption.textContent = item.caption;
    if (productOriginal) productOriginal.href = item.src;
    if (productStatus) productStatus.textContent = item.status;
    productImage.alt = item.alt;

    const request = ++productRequest;
    if (animate) productViewer?.classList.add('is-switching');
    const finish = () => {
      if (request !== productRequest) return;
      productViewer?.classList.remove('is-switching');
    };
    productImage.addEventListener('load', finish, { once: true });
    productImage.addEventListener('error', () => {
      if (request !== productRequest) return;
      productViewer?.classList.remove('is-switching');
      showToast('截图载入失败，请打开原图链接');
    }, { once: true });
    productImage.src = item.src;
    if (productImage.complete) window.requestAnimationFrame(finish);
  }

  productTabs.forEach((tab, index) => {
    tab.addEventListener('click', () => setProductView(tab.dataset.productView));
    tab.addEventListener('keydown', event => {
      let targetIndex = index;
      if (event.key === 'ArrowRight') targetIndex = (index + 1) % productTabs.length;
      else if (event.key === 'ArrowLeft') targetIndex = (index - 1 + productTabs.length) % productTabs.length;
      else if (event.key === 'Home') targetIndex = 0;
      else if (event.key === 'End') targetIndex = productTabs.length - 1;
      else return;
      event.preventDefault();
      const target = productTabs[targetIndex];
      target.focus();
      setProductView(target.dataset.productView);
    });
  });
  function setProfile(key) {
    const item = profiles[key] || profiles['max-breaker'];
    qsa('[data-profile]').forEach(tab => {
      const active = tab.dataset.profile === key;
      tab.classList.toggle('is-active', active);
      tab.setAttribute('aria-selected', String(active));
    });
    qsa('[data-profile-target]').forEach(button => button.classList.toggle('active', button.dataset.profileTarget === key));
    const bind = { 'data-profile-title': item.title, 'data-profile-code': item.code, 'data-profile-accent': item.accent, 'data-profile-route': item.route, 'data-profile-summary': item.summary, 'data-profile-command': item.command, 'data-live-profile': item.title, 'data-live-route': item.route.split(' / ')[0], 'data-live-stage': item.liveStage };
    Object.entries(bind).forEach(([attribute, value]) => qsa(`[${attribute}]`).forEach(node => { node.textContent = value; }));
    qsa('[data-profile-directives]').forEach(container => {
      container.innerHTML = item.directives.map((text, index) => `<div><span>${String(index + 1).padStart(2, '0')}</span><p>${text}</p></div>`).join('');
    });
    qsa('[data-profile-copy]').forEach(button => { button.dataset.copy = item.command; });
    qsa('[data-dialog-profile]').forEach(node => { node.textContent = item.title; });
  }

  qsa('[data-profile]').forEach(tab => tab.addEventListener('click', () => setProfile(tab.dataset.profile)));
  qsa('[data-profile-target]').forEach(button => button.addEventListener('click', () => {
    setProfile(button.dataset.profileTarget);
    qs('#profiles')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }));
  qsa('[data-copy]').forEach(button => button.addEventListener('click', () => copyText(button.dataset.copy)));

  qsa('[data-arch]').forEach(node => node.addEventListener('click', () => {
    const item = architecture[node.dataset.arch];
    if (!item) return;
    qsa('[data-arch]').forEach(button => button.classList.toggle('is-selected', button === node));
    const bind = { 'data-arch-index': item.index, 'data-arch-kicker': item.kicker, 'data-arch-title': item.title, 'data-arch-copy': item.copy, 'data-arch-files': item.files, 'data-arch-signal': item.signal };
    Object.entries(bind).forEach(([attribute, value]) => qsa(`[${attribute}]`).forEach(target => { target.textContent = value; }));
  }));

  const dialog = qs('[data-console-dialog]');
  const openDialog = () => { if (!dialog) return; if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', ''); document.body.classList.add('dialog-open'); };
  const closeDialog = () => { if (!dialog) return; if (typeof dialog.close === 'function') dialog.close(); else dialog.removeAttribute('open'); document.body.classList.remove('dialog-open'); };
  qsa('[data-open-console]').forEach(button => button.addEventListener('click', openDialog));
  qsa('[data-close-console]').forEach(button => button.addEventListener('click', closeDialog));
  dialog?.addEventListener('click', event => { if (event.target === dialog) closeDialog(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && dialog?.open) closeDialog(); });

  const toggle = qs('.nav-toggle');
  const nav = qs('.main-nav');
  toggle?.addEventListener('click', () => { const open = nav?.classList.toggle('is-open'); toggle.setAttribute('aria-expanded', String(Boolean(open))); });
  qsa('.main-nav a').forEach(link => link.addEventListener('click', () => { nav?.classList.remove('is-open'); toggle?.setAttribute('aria-expanded', 'false'); }));

  const topbar = qs('[data-topbar]');
  let lastScroll = 0;
  window.addEventListener('scroll', () => { const current = window.scrollY; topbar?.classList.toggle('is-scrolled', current > 12); lastScroll = current; }, { passive: true });
  setProductView('active', { animate: false });
  setProfile('max-breaker');
})();
