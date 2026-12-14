(() => {
  "use strict";
  let sessionToken = null;
  let busy = false;
  const transcript = document.querySelector("#transcript");
  const notice = document.querySelector("#notice");
  const chatForm = document.querySelector("#chat-form");
  const quizForm = document.querySelector("#quiz-start");
  const sendButton = document.querySelector("#send");
  const messageInput = document.querySelector("#message");
  const b64url = bytes => {
    let binary = "";
    bytes.forEach(byte => { binary += String.fromCharCode(byte); });
    return btoa(binary).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/g,"");
  };
  const setBusy = value => { busy = value; sendButton.disabled = value; messageInput.disabled = value; transcript.setAttribute("aria-busy",String(value)); };
  const text = (parent, tag, value, className) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    node.textContent = value;
    parent.append(node);
    return node;
  };
  const api = async (path, payload) => {
    const headers = {"Content-Type":"application/json"};
    if (sessionToken) headers["X-Aidvisor-Session"] = sessionToken;
    const response = await fetch(path,{method:"POST",headers,body:JSON.stringify(payload || {})});
    let data;
    try { data = await response.json(); } catch (_) { data = {}; }
    if (!response.ok) throw new Error(data.detail || "The request could not be completed.");
    return data;
  };
  const withoutInlineSources = value => value
    .replace(/\[(?:cornell_roster|cu_reviews|cornell_programs_catalog)\](?:\([^)]*\))?/gi,"")
    .replace(/\[[^\]]+\]\(https?:\/\/(?:www\.)?(?:cureviews\.org|classes\.cornell\.edu|catalog\.cornell\.edu)\/[^)]*\)/gi,"")
    .replace(/https?:\/\/(?:www\.)?(?:cureviews\.org|classes\.cornell\.edu|catalog\.cornell\.edu)\/[^\s)\]]*/gi,"")
    .replace(/[ \t]+([.,;:!?])/g,"$1").trim();
  function renderInlineMarkdown(parent, value) {
    const pattern = /(\*\*[^*\n]+\*\*|__[^_\n]+__|`[^`\n]+`|\*[^*\n]+\*|_[^_\n]+_|\[[^\]]+\]\(https?:\/\/[^\s)]+\))/g;
    let offset=0;
    for (const match of value.matchAll(pattern)) {
      if (match.index>offset) parent.append(document.createTextNode(value.slice(offset,match.index)));
      const token=match[0]; let node;
      if(token.startsWith("**")||token.startsWith("__")) { node=document.createElement("strong"); node.textContent=token.slice(2,-2); }
      else if(token.startsWith("`")) { node=document.createElement("code"); node.textContent=token.slice(1,-1); }
      else if(token.startsWith("*")||token.startsWith("_")) { node=document.createElement("em"); node.textContent=token.slice(1,-1); }
      else {
        const link=token.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/);
        const url=link ? safeMarkdownLink(link[2]) : null;
        if(url) { node=document.createElement("a"); node.href=url.href; node.target="_blank"; node.rel="noopener noreferrer"; node.textContent=link[1]; }
        else { node=document.createTextNode(link ? link[1] : token); }
      }
      parent.append(node); offset=match.index+token.length;
    }
    if(offset<value.length) parent.append(document.createTextNode(value.slice(offset)));
  }
  function safeMarkdownLink(value) {
    try {
      const url=new URL(value);
      const host=url.hostname.toLowerCase();
      const allowed=host==="cornell.edu"||host.endsWith(".cornell.edu")||host==="classes.cornell.edu"||host==="catalog.cornell.edu"||host==="www.cureviews.org"||host==="cureviews.org";
      return url.protocol==="https:"&&allowed?url:null;
    } catch (_) { return null; }
  }
  function renderMarkdown(parent, raw) {
    const lines=raw.replace(/\r\n?/g,"\n").split("\n");
    let index=0;
    while(index<lines.length) {
      if(!lines[index].trim()) { index++; continue; }
      if(/^\s*```/.test(lines[index])) {
        index++; const code=[];
        while(index<lines.length&&!/^\s*```/.test(lines[index])) code.push(lines[index++]);
        if(index<lines.length) index++;
        const pre=document.createElement("pre"); const node=document.createElement("code"); node.textContent=code.join("\n"); pre.append(node); parent.append(pre); continue;
      }
      const heading=lines[index].match(/^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$/);
      if(heading) { const node=document.createElement(`h${heading[1].length}`); renderInlineMarkdown(node,heading[2]); parent.append(node); index++; continue; }
      if(/^\s{0,3}([-*_]\s*){3,}$/.test(lines[index])) { parent.append(document.createElement("hr")); index++; continue; }
      if(/^\s*>/.test(lines[index])) {
        const quote=document.createElement("blockquote");
        while(index<lines.length&&/^\s*>/.test(lines[index])) { const p=document.createElement("p"); renderInlineMarkdown(p,lines[index++].replace(/^\s*>\s?/,"")); quote.append(p); }
        parent.append(quote); continue;
      }
      const bullet=lines[index].match(/^\s*[-*+]\s+(.+)$/); const numbered=lines[index].match(/^\s*\d+[.)]\s+(.+)$/);
      if(bullet||numbered) {
        const list=document.createElement(numbered?"ol":"ul");
        while(index<lines.length) { const item=lines[index].match(numbered?/^\s*\d+[.)]\s+(.+)$/:/^\s*[-*+]\s+(.+)$/); if(!item) break; const li=document.createElement("li"); renderInlineMarkdown(li,item[1]); list.append(li); index++; }
        parent.append(list); continue;
      }
      const paragraph=[];
      while(index<lines.length&&lines[index].trim()&&!/^\s*```/.test(lines[index])&&!/^\s{0,3}#{1,6}\s/.test(lines[index])&&!/^\s*>/.test(lines[index])&&!/^\s*[-*+]\s+/.test(lines[index])&&!/^\s*\d+[.)]\s+/.test(lines[index])) paragraph.push(lines[index++]);
      const p=document.createElement("p"); paragraph.forEach((line,lineIndex)=>{if(lineIndex)p.append(document.createElement("br"));renderInlineMarkdown(p,line);}); parent.append(p);
    }
  }
  function appendCitationList(parent,citations,title="Sources") {
    if (!citations || !citations.length) return;
    const disclosure=document.createElement("details"); disclosure.className="source-disclosure";
    text(disclosure,"summary",`${title} (${citations.length})`);
    const list=document.createElement("ul"); list.className="citation-list";
    for (const citation of citations) {
      const parsed=new URL(citation.url);
      const expected={cornell_roster:"classes.cornell.edu",cu_reviews:"www.cureviews.org",cornell_programs_catalog:"catalog.cornell.edu"}[citation.source_name];
      if(parsed.protocol!=="https:"||parsed.hostname!==expected) continue;
      const li=document.createElement("li");const a=document.createElement("a");a.href=parsed.href;a.target="_blank";a.rel="noopener noreferrer";
      a.textContent=`${citation.source_name.replaceAll("_"," ")}${citation.source_locator?` · ${citation.source_locator}`:""}`;li.append(a);list.append(li);
    }
    if(list.childNodes.length) { disclosure.append(list); parent.append(disclosure); }
  }
  const internalCatalogMessages = new Set([
    "Requirement group exceeded the 8,000-character processing bound and was omitted.",
    "Requirement group contains language flagged for human review."
  ]);
  const isInternalCatalogIssue = issue => issue.source_name === "cornell_programs_catalog" && internalCatalogMessages.has(issue.message);
  const workLabel = seconds => {
    if (!Number.isFinite(seconds) || seconds < 0) return "Work details";
    const total = Math.round(seconds);
    return `Worked for ${Math.floor(total / 60)}m ${String(total % 60).padStart(2,"0")}s`;
  };
  function renderResult(result, article) {
    if (!result) return;
    const card = document.createElement("div"); card.className = "result-card";
    const work = document.createElement("div"); work.className = "work-details";
    for (const tool of result.tool_results || []) {
      text(work,"h3",`${tool.name}: ${tool.status}`);
      if (tool.summary) text(work,"p",tool.summary);
      if (tool.plan) {
        text(work,"p","The assistant's recommendation is advisory. Deterministic validation is shown separately below.");
        text(work,"p",`Plan status: ${tool.plan.status[0].toUpperCase()+tool.plan.status.slice(1)} · Deterministic validation: ${tool.plan.validation_status}`);
      }
      if (tool.assessment) text(work,"p",tool.assessment.rationale);
    }
    if (work.childNodes.length) {
      const disclosure=document.createElement("details"); disclosure.className="work-disclosure";
      text(disclosure,"summary",workLabel(result.work_duration_seconds));
      disclosure.append(work); card.append(disclosure);
    }
    for (const issue of result.issues || []) {
      if (!isInternalCatalogIssue(issue)) text(card,"p",`${issue.source_name}: ${issue.message}`,"finding");
    }
    for (const uncertainty of result.uncertainty || []) {
      if (uncertainty !== "Some planning operations could not be completed; review the tool details below.") {
        text(card,"p",uncertainty,"finding");
      }
    }
    appendCitationList(card,result.citations || []);
    if (card.childNodes.length) article.append(card);
  }
  function renderTurn(entry) {
    const article = document.createElement("article"); article.className = `turn ${entry.role}`;
    text(article,"div",entry.role === "user" ? "You" : "Course AIdvisor","turn-label");
    const body=document.createElement("div"); body.className="message-body";
    renderMarkdown(body,entry.role === "assistant" ? withoutInlineSources(entry.content) : entry.content);
    article.append(body);
    renderResult(entry.result,article); transcript.append(article); transcript.scrollTop = transcript.scrollHeight;
  }
  function renderTranscript(entries) {
    transcript.replaceChildren();
    if (!entries.length) text(transcript,"p","Hi! I can help you explore Cornell courses and programs, compare requirements, or think through a possible course plan. What would you like to work on?");
    entries.forEach(renderTurn);
  }
  function renderQuiz(quiz) {
    if (!quiz) return;
    document.querySelector("#quiz-host")?.remove();
    const panel = document.querySelector(".quiz-panel"); panel.open = true;
    const form = document.createElement("form"); form.id = "quiz-answer"; form.dataset.testid = "quiz-answer-form";
    text(form,"h3",`Placement quiz: ${quiz.sequence_label}`);
    for (const q of quiz.questions) {
      const field = document.createElement("fieldset"); field.className = "quiz-question"; const legend = document.createElement("legend"); legend.textContent = q.prompt; field.append(legend);
      for (const choice of q.choices) { const label = document.createElement("label"); const radio = document.createElement("input"); radio.type="radio"; radio.name=q.question_id; radio.value=choice.choice_id; radio.required=true; label.append(radio,document.createTextNode(choice.text)); field.append(label); }
      form.append(field);
    }
    appendCitationList(form,quiz.questions.flatMap(q=>q.citations||[]),"Quiz evidence");
    const submit = document.createElement("button"); submit.type="submit"; submit.textContent="Submit all answers"; submit.dataset.testid="quiz-submit"; form.append(submit);
    const host = document.createElement("div"); host.id="quiz-host"; host.replaceChildren(form); panel.append(host);
    form.addEventListener("submit", async event => {
      event.preventDefault(); if (busy) return;
      const answers = quiz.questions.map(q => ({question_id:q.question_id,selected_choice_id:new FormData(form).get(q.question_id)}));
      if (answers.some(a => !a.selected_choice_id)) { notice.textContent="Please answer every question before submitting."; return; }
      submit.disabled=true; setBusy(true); notice.textContent="Scoring your answers…";
      try { const data=await api("/api/quiz/assessment",{answers}); const result=data.assessment; const box=document.createElement("section"); box.className="quiz-result"; text(box,"h3","Placement result — informational only"); if(result.score !== null) text(box,"p",`Weighted score: ${(result.score*100).toFixed(1)}%`); text(box,"p",`Passing and readiness criterion: ${quiz.readiness_criterion}`); text(box,"p",result.rationale); if(result.suggested_start_course) text(box,"p",`Suggested starting course: ${result.suggested_start_course}`); if(quiz.score_bands.length){text(box,"h4","Score bands and recommendations");quiz.score_bands.forEach((band,index)=>{const upper=index+1<quiz.score_bands.length?` to under ${(quiz.score_bands[index+1].minimum_score*100).toFixed(1)}%`:" and above";const matched=result.score!==null&&band.minimum_score<=result.score&&(index+1===quiz.score_bands.length||result.score<quiz.score_bands[index+1].minimum_score);text(box,"p",`${(band.minimum_score*100).toFixed(1)}%${upper} → ${band.suggested_start_course}${matched?" · Your result":""}. ${band.rationale}`);});} host.append(box); notice.textContent="Quiz submitted."; }
      catch(error) { notice.textContent=error.message; submit.disabled=false; }
      finally { setBusy(false); }
    });
  }
  async function startSession() {
    const bytes = crypto.getRandomValues(new Uint8Array(32)); sessionToken=b64url(bytes);
    await api("/api/session/start",{session_token:sessionToken});
  }
  chatForm.addEventListener("submit",async event=>{
    event.preventDefault(); const value=messageInput.value.trim(); if(!value || busy || !sessionToken) return;
    setBusy(true); notice.textContent=""; const temporary=document.createElement("article"); temporary.className="turn user"; text(temporary,"div","You","turn-label"); const body=document.createElement("div");body.className="message-body";renderMarkdown(body,value);temporary.append(body);transcript.append(temporary); const status=text(transcript,"p","Finding relevant course and program sources…","processing-status"); status.setAttribute("role","status"); status.setAttribute("aria-live","polite"); transcript.scrollTop=transcript.scrollHeight;
    let tracking=true; let pollTimer;
    const pollProgress=async()=>{
      try {
        const response=await fetch("/api/chat/progress",{headers:{"X-Aidvisor-Session":sessionToken}});
        if(response.ok) { const progress=await response.json(); if(tracking&&progress.status) status.textContent=progress.status; }
      } catch (_) { /* Keep the last known status if polling fails. */ }
      if(tracking) pollTimer=setTimeout(pollProgress,350);
    };
    pollTimer=setTimeout(pollProgress,300);
    try { const data=await api("/api/chat",{message:value}); renderTranscript(data.transcript); if(data.quiz) renderQuiz(data.quiz); messageInput.value=""; notice.textContent=""; }
    catch(error) { status.classList.remove("processing-status"); status.textContent=error.message; notice.textContent=""; }
    finally { tracking=false; clearTimeout(pollTimer); setBusy(false); messageInput.focus(); }
  });
  quizForm.addEventListener("submit",async event=>{
    event.preventDefault(); if(busy || !sessionToken) return;
    const form=new FormData(quizForm); const codes=String(form.get("codes")).split(",").map(x=>x.trim()).filter(Boolean);
    setBusy(true); const startButton=quizForm.querySelector("button[type=submit]"); startButton.disabled=true; notice.textContent="Preparing a quiz from the selected course sequence…";
    try { const data=await api("/api/quiz/start",{sequence_label:String(form.get("label")).trim(),term:String(form.get("term")).trim().toUpperCase(),course_codes:codes}); if(data.quiz) { document.querySelector("#quiz-host")?.remove(); renderQuiz(data.quiz); notice.textContent=""; } else notice.textContent=data.message; }
    catch(error) { notice.textContent=error.message; }
    finally { setBusy(false); startButton.disabled=false; }
  });
  document.querySelector("#reset").addEventListener("click",async()=>{
    const old=sessionToken; sessionToken=null;
    try { if(old) await fetch("/api/session/end",{method:"POST",headers:{"X-Aidvisor-Session":old,"Content-Type":"application/json"},body:"{}",keepalive:true}); } catch (_) {}
    document.querySelector("#quiz-host")?.remove(); renderTranscript([]); notice.textContent="";
    try { await startSession(); } catch(error) { notice.textContent=error.message; }
  });
  window.addEventListener("pagehide",()=>{ if(!sessionToken)return; const headers={"X-Aidvisor-Session":sessionToken,"Content-Type":"application/json"}; fetch("/api/session/end",{method:"POST",headers,body:"{}",keepalive:true}).catch(()=>{}); sessionToken=null; });
  renderTranscript([]); startSession().catch(error=>{notice.textContent=error.message;});
})();
