(function(){
  "use strict";
  function $(id){return document.getElementById(id);}
  function num(id){var el=$(id); if(!el) return NaN; var v=parseFloat(el.value); return isFinite(v)?v:NaN;}
  function fmt(n,d){return n.toLocaleString("en-US",{maximumFractionDigits:d===undefined?0:d,minimumFractionDigits:d===undefined?0:d});}
  function money(n){return "$"+fmt(Math.round(n/10)*10);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}

  // County jump
  var jump=$("county-jump");
  if(jump){jump.addEventListener("submit",function(ev){ev.preventDefault();var v=$("county-select").value; if(v){window.location.href=v;}});}

  // County filter
  var cf=$("county-filter"), grid=$("county-grid");
  if(cf&&grid){cf.addEventListener("input",function(){
    var q=cf.value.trim().toLowerCase(), shown=0;
    grid.querySelectorAll(".county-card").forEach(function(c){var ok=!q||c.getAttribute("data-county").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("county-empty").hidden=shown>0;
  });}

  // Listing filter
  var lf=$("listing-filter"), lg=$("listing-grid");
  if(lf&&lg){lf.addEventListener("input",function(){
    var q=lf.value.trim().toLowerCase(), shown=0;
    lg.querySelectorAll(".listing").forEach(function(c){var ok=!q||c.getAttribute("data-search").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("listing-empty").hidden=shown>0;
  });}


  // Hydrovac cost & truck-hour estimator (illustrative 2026 Florida B2B planning ranges)
  var JOBS={
    pothole:{label:"Utility potholing / daylighting", rate:[325,475], min:2, disp:[150,400]},
    slot:{label:"Slot trenching / narrow dig", rate:[350,525], min:3, disp:[200,500]},
    cleanout:{label:"Storm drain / lift station / culvert vac-truck cleanout", rate:[300,450], min:2, disp:[175,450]},
    emergency:{label:"Emergency utility expose / 24-7 dispatch", rate:[425,650], min:3, disp:[200,500]}
  };
  var MOB=[150,350];
  var ef=$("est-form");
  function renderEst(){
    var out=$("est-result"); if(!out||!$("est-job")) return;
    var job=JOBS[$("est-job").value]||JOBS.pothole;
    var hEl=$("est-hours"), hours=parseInt(hEl.value,10); if(!isFinite(hours)) hours=4;
    hours=Math.min(12,Math.max(2,hours));
    var outH=$("est-hours-out"); if(outH) outH.textContent=hours;
    var disp=$("est-disposal").checked;
    var billed=Math.max(hours,job.min);
    var truckLo=job.rate[0]*billed, truckHi=job.rate[1]*billed;
    var rows='<tr><td>Truck time: '+esc(job.label)+'<br><small class="muted">'+billed+' billed hr'+(billed!==1?'s':'')+' at '+money(job.rate[0])+' – '+money(job.rate[1])+' per truck hour'+(billed>hours?' (includes a '+job.min+'-hour minimum)':'')+'</small></td><td>'+money(truckLo)+' – '+money(truckHi)+'</td></tr>';
    var lo=truckLo, hi=truckHi;
    if(disp){
      rows+='<tr><td>Dump / disposal fees<br><small class="muted">Depends on debris volume and distance to an approved disposal site</small></td><td>+ '+money(job.disp[0])+' – '+money(job.disp[1])+'</td></tr>';
      rows+='<tr><td>Travel mobilization<br><small class="muted">Getting the truck and crew to and from the job site</small></td><td>+ '+money(MOB[0])+' – '+money(MOB[1])+'</td></tr>';
      lo+=job.disp[0]+MOB[0]; hi+=job.disp[1]+MOB[1];
    }
    out.innerHTML='<h3>Illustrative 2026 Florida planning range</h3><div class="big range">'+money(lo)+' – '+money(hi)+'</div>'+
      '<p class="small muted">'+esc(job.label)+', '+hours+' on-site truck hour'+(hours!==1?'s':'')+(disp?', including disposal and mobilization.':', truck time only.')+'</p>'+
      '<table class="breakdown"><thead><tr><th>Item</th><th>Estimate</th></tr></thead><tbody>'+rows+'</tbody><tfoot><tr><td>Estimated total</td><td>'+money(lo)+' – '+money(hi)+'</td></tr></tfoot></table>'+
      '<div class="reminder"><strong>Before you dig:</strong> notify <a href="https://sunshine811.com/" target="_blank" rel="noopener noreferrer">Sunshine 811</a> at least 2 full business days before excavation. Inside the tolerance zone, Florida law calls for hand digging, pot holing, soft digging, vacuum excavation, or similar methods. Traffic control, night or weekend work, permits, and private locating are not included. See our <a href="/guides/#sunshine-811">Sunshine 811 guide</a>.</div>'+
      '<div class="links-row"><a class="btn btn-primary btn-sm" href="#quote-request">Request free local quotes</a></div>';
  }
  if(ef){
    ef.addEventListener("submit",function(ev){ev.preventDefault();renderEst();});
    ["est-job","est-disposal"].forEach(function(id){var el=$(id); if(el) el.addEventListener("change",renderEst);});
    var hr=$("est-hours"); if(hr) hr.addEventListener("input",renderEst);
    renderEst();
  }

  // Quote request form: build a pre-filled mailto: email locally (no third-party form service)
  function qval(form,name){var el=form.elements[name]; return el?String(el.value||"").trim():"";}
  function copyText(text,done,fallbackBox){
    function fallback(){
      var ta=fallbackBox;
      if(ta){ta.hidden=false; ta.value=text; ta.focus(); ta.select();
        try{ if(document.execCommand("copy")){ done("Copied!"); return; } }catch(e){}
        done("Select the text below and copy it.");
      } else { done("Copying isn't available in this browser."); }
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){done("Copied!");},fallback);
    } else { fallback(); }
  }
  var qforms=document.querySelectorAll("form.quote-form");
  Array.prototype.forEach.call(qforms,function(form){
    form.addEventListener("submit",function(ev){
      ev.preventDefault();
      var missing=null;
      ["name","contact","county","service"].forEach(function(n){
        var el=form.elements[n]; if(!el) return;
        var ok=qval(form,n)!=="";
        if(el.setCustomValidity) el.setCustomValidity(ok?"":"Please fill out this field.");
        if(!ok&&!missing) missing=el;
      });
      if(missing){ if(form.reportValidity) form.reportValidity(); else missing.focus(); return; }
      var to=form.getAttribute("data-quote-to");
      var kind=form.getAttribute("data-quote-kind")||"Quote";
      var name=qval(form,"name"), contact=qval(form,"contact"), county=qval(form,"county"), service=qval(form,"service"), details=qval(form,"details");
      var subj=county+" "+kind+" Quote Request";
      var body="Hello,\n\nI would like to request a free local quote.\n\n"+
        "Name: "+name+"\n"+
        "Contact (email or phone): "+contact+"\n"+
        "County: "+county+"\n"+
        "Service needed: "+service+"\n"+
        "Project details: "+(details||"(none provided)")+"\n\n"+
        "Thank you!";
      var href="mailto:"+to+"?subject="+encodeURIComponent(subj)+"&body="+encodeURIComponent(body);
      var status=form.querySelector(".quote-status");
      if(status){
        status.innerHTML='<p>Your email app should open with your quote request pre-filled to <strong>'+esc(to)+'</strong>. Didn\'t open? <a class="quote-open-link" href="'+esc(href)+'">Open email link</a> or tap <strong>Copy request text</strong> below.</p>'+
          '<div class="quote-status-actions"><button type="button" class="btn btn-primary btn-sm quote-copy">Copy request text</button><span class="quote-copy-done" aria-live="polite"></span></div>'+
          '<textarea class="quote-copy-fallback" rows="7" readonly hidden aria-label="Quote request text"></textarea>';
        status.hidden=false;
        var btn=status.querySelector(".quote-copy");
        var full="To: "+to+"\nSubject: "+subj+"\n\n"+body;
        btn.addEventListener("click",function(){
          copyText(full,function(msg){status.querySelector(".quote-copy-done").textContent=msg;},status.querySelector(".quote-copy-fallback"));
        });
      }
      window.location.href=href;
    });
    form.addEventListener("input",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
    form.addEventListener("change",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
  });
})();
