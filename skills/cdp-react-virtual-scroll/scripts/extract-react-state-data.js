/**
 * React Fiber树直接数据提取脚本
 * 
 * 用途：从React虚拟列表页面的fiber树中提取完整数据数组，
 *       绕过虚拟列表的DOM渲染限制。
 * 
 * 使用方法：在浏览器CDP的 Runtime.evaluate 中执行此代码，
 *          或直接粘贴到浏览器DevTools控制台运行。
 * 
 * 适用网站：React虚拟滚动页面，如腾讯会议转写页、
 *          长列表React应用等。
 */

(function extractReactStateData() {
  const results = { success: false, itemCount: 0, items: [], error: null };

  try {
    // === Step 1: 寻找React挂载点 ===
    let container = document.querySelector('.minutes-module-list')
      || document.querySelector('[class*="paragraphs"]')
      || document.querySelector('[class*="minutes-module"]')
      || document.querySelector('#root')
      || document.body;

    // 向上找有fiber的节点
    let fiberKey = null;
    let walk = container;
    for (let i = 0; i < 10 && walk; i++) {
      fiberKey = Object.keys(walk).find(k => k.startsWith('__reactFiber'));
      if (fiberKey) { container = walk; break; }
      walk = walk.parentElement;
    }

    if (!fiberKey) {
      throw new Error('No React fiber found on page');
    }

    // === Step 2: 广度优先遍历fiber树 ===
    let fiber = container[fiberKey];
    let queue = [fiber];
    let dataArray = null;
    let dataSource = null;
    let visited = new Set();

    while (queue.length > 0) {
      let node = queue.shift();
      if (!node || visited.has(node)) continue;
      visited.add(node);

      // 检查 memoizedState 链
      let ms = node.memoizedState;
      let chainIdx = 0;
      while (ms) {
        // 模式1: e.data 数组
        if (ms.e && ms.e.data && Array.isArray(ms.e.data) && ms.e.data.length > 3) {
          dataArray = ms.e.data;
          dataSource = `memoizedState[${chainIdx}].e.data`;
          break;
        }
        // 模式2: items 数组
        if (ms.items && Array.isArray(ms.items) && ms.items.length > 3) {
          dataArray = ms.items;
          dataSource = `memoizedState[${chainIdx}].items`;
          break;
        }
        // 模式3: list 数组
        if (ms.list && Array.isArray(ms.list) && ms.list.length > 3) {
          dataArray = ms.list;
          dataSource = `memoizedState[${chainIdx}].list`;
          break;
        }
        // 模式4: queue.lastRenderedState
        if (ms.queue && ms.queue.lastRenderedState 
            && Array.isArray(ms.queue.lastRenderedState)) {
          dataArray = ms.queue.lastRenderedState;
          dataSource = `memoizedState[${chainIdx}].queue.lastRenderedState`;
          break;
        }
        ms = ms.next;
        chainIdx++;
      }
      if (dataArray) break;

      // 继续遍历
      if (node.child) queue.push(node.child);
      if (node.sibling) queue.push(node.sibling);
      // 检查 return 链（有些数据在父fiber）
      if (node.return && !visited.has(node.return)) {
        queue.push(node.return);
      }
    }

    if (!dataArray) {
      throw new Error('No data array found in React fiber tree');
    }

    // === Step 3: 提取并格式化数据 ===
    results.success = true;
    results.itemCount = dataArray.length;
    results.dataSource = dataSource;

    // 提取前20条作为预览
    const sampleSize = Math.min(20, dataArray.length);
    for (let i = 0; i < sampleSize; i++) {
      const item = dataArray[i];
      const entry = {
        index: i,
        speaker: item.speakerName || item.speaker || item.nickname || '',
        time: item.startTime || item.start_time || item.time || '',
        timestamp: item.timestamp || '',
        // 优先提取文本内容
        text: item.content || item.text || item.sentence || '',
      };
      
      // 如果文本在嵌套的 sentences 数组里
      if (!entry.text && Array.isArray(item.sentences)) {
        entry.text = item.sentences
          .map(s => s.text || s.content || s.sentence || '')
          .filter(Boolean)
          .join('');
      }
      
      // 如果文本在 words 数组里
      if (!entry.text && Array.isArray(item.words)) {
        entry.text = item.words
          .map(w => w.text || w.word || w.content || '')
          .filter(Boolean)
          .join('');
      }
      
      results.items.push(entry);
    }

    // === Step 4: 附加信息 ===
    results.metadata = {
      domVisibleCount: document.querySelectorAll('[data-pid]')?.length || 0,
      domInnerTextLength: document.querySelector('.minutes-module-list')?.innerText?.length || 0,
      hiddenItems: dataArray.length - results.metadata.domVisibleCount,
    };

    // 输出完整数据作为序列化字符串（用于在CDP中提取到全部数据）
    const fullText = dataArray.map((item, i) => {
      let speaker = item.speakerName || item.speaker || '[unknown]';
      let time = item.startTime || item.start_time || item.time || '';
      let text = item.content || item.text || item.sentence || '';
      if (!text && Array.isArray(item.sentences)) {
        text = item.sentences.map(s => s.text || s.content || '').join('');
      }
      return `【${i + 1}/${dataArray.length}】${speaker} ${time}\n${text}`;
    }).join('\n\n');
    
    results.fullText = fullText;
    results.fullTextLength = fullText.length;

  } catch (e) {
    results.error = e.message;
    results.stack = e.stack;
  }

  return results;
})();
