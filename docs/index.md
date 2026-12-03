---
layout: page
sidebar: false
aside: false
outline: false
pageClass: home-page
---

<div class="home">
  <div class="hero">
    <p class="eyebrow">Forward Deployed Engineer · 学习路径</p>
    <h1>FDE 的工作，<br />是一条<em>六段链路</em>。</h1>
    <p class="lede">
      需求 → 数据 → Agent → 评测 → 部署 → 复用与移交。六段里只有 Agent 这一段是调模型，其余五段都是工程——所以这个站的课时也按这个比例分配：工程讲透，模型讲够。
    </p>
    <div class="cta">
      <a class="btn primary" href="/learn/00/">从 00 进场 开始</a>
      <a class="btn" href="/about">这个站怎么用</a>
    </div>
  </div>

  <ProgressSummary />

  <section>
    <div class="sec-head">
      <h2>进场，然后六段链路</h2>
      <small>点击任一段进入 · 灰色段正在编写</small>
    </div>
    <div class="chain-wrap">
      <ChainMap />
      <p class="chain-sub">每一段都围绕同一个案例：私域复购运营 Agent</p>
    </div>
  </section>

  <section>
    <div class="sec-head">
      <h2>这个站怎么用</h2>
      <small>三个角色：路线图、知识库、实战手册</small>
    </div>
    <div class="home-grid">
      <div class="card">
        <h3>当路线图</h3>
        <p>首页链路就是学习顺序：先进场，再走六段。每段固定几个模块：这段在干什么 → 知识卡 → 工具链 → 动手 Lab → 常见坑 → 学完能做到 → 延伸资源。学完一项就点“标记完成”，进度存在你的浏览器里。</p>
      </div>
      <div class="card">
        <h3>当知识库</h3>
        <p>每段 3–7 张知识卡，每张卡只讲一个概念：为什么重要、怎么做、放到案例里是什么样、自测。每张卡底部有“别人会问什么”，看完还有疑问就点页面底部“问老师”。</p>
      </div>
      <div class="card">
        <h3>当实战手册</h3>
        <p>每段一个 Lab，产出物明确，全部围绕同一个案例往下走。数据阶段开始会用到你本地的 Dify 和 Docker——它们不是额外负担，正是这门课的基础设施。</p>
      </div>
    </div>
  </section>

  <section>
    <div class="sec-head">
      <h2>贯穿案例：私域复购运营 Agent</h2>
      <small>六段做的是同一个项目</small>
    </div>
    <div class="home-grid">
      <div class="card">
        <h3>它每天干什么</h3>
        <ul>
          <li>早上拉昨日订单和活跃数据</li>
          <li>给沉睡用户分层，生成个性化话术和优惠券</li>
          <li>运营审批后，通过企业微信触达</li>
          <li>回流数据进入评测，下一轮迭代</li>
        </ul>
      </div>
      <div class="card">
        <h3>每段各自的产出</h3>
        <ul>
          <li>00 进场：场景打分表 + 关键人地图</li>
          <li>01 需求：目标流程图 + 需求卡 + 15 条验收用例 + 成本表</li>
          <li>02 数据：用户 360 标签表 + 知识库 + 质量报告</li>
          <li>03 Agent：触达工作流 + 诊断 Agent + 运行轨迹</li>
          <li>04 评测：评测集 + pass^k 报告 + 归因表 + 门禁</li>
          <li>05 部署：架构图 + 评审清单 + 灰度计划 + 容器与调度服务</li>
          <li>06 复用与移交：MCP server + Skill 与规则库 + 评测集模板 + runbook 与架构文档</li>
        </ul>
      </div>
    </div>
    <p class="chain-sub">每一段的产出都汇进 <a href="/learn/case-file">案例档案</a>，可以随时回头看项目全貌</p>
  </section>

  <p class="motto">六段里只有 Agent 这一段是调模型，其余五段都是工程。这也是大量课时主要花在什么地方——<b>能把模型用起来的是工程师，能把项目交付出去的才是 FDE。</b></p>
</div>
