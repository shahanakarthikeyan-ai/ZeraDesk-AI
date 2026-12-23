const $=id=>document.getElementById(id);
const notice=(msg)=>{const n=$("notice");n.textContent=msg;n.classList.add("show")};
const hideNotice=()=>{$("notice").classList.remove("show")};
const auth=$("auth"),profile=$("profile"),reg=$("registerForm"),login=$("loginForm"),profileForm=$("profileForm");
function switchMode(mode){$("registerTab").classList.toggle("selected",mode==="register");$("loginTab").classList.toggle("selected",mode==="login");reg.classList.toggle("hidden",mode!=="register");login.classList.toggle("hidden",mode!=="login");hideNotice()}
$("registerTab").onclick=()=>switchMode("register");$("loginTab").onclick=()=>switchMode("login");
function formData(form){return Object.fromEntries(new FormData(form).entries())}
async function api(url,method="GET",body){const r=await fetch(url,{method,headers:{"Content-Type":"application/json"},body:body?JSON.stringify(body):undefined});const d=await r.json();if(!r.ok)throw Error(d.error||"Request failed");return d}
function showProfile(c){auth.classList.add("hidden");profile.classList.remove("hidden");$("welcome").textContent=`Hello, ${c.full_name}`;for(const [k,v] of Object.entries(c)){const el=profileForm.elements[k];if(el)el.value=v??""}}
reg.onsubmit=async e=>{e.preventDefault();hideNotice();const d=formData(reg);d.consent=reg.elements.consent.checked;try{const out=await api("/api/customer/register","POST",d);showProfile(out.customer);notice(out.notice)}catch(err){notice(err.message)}};
login.onsubmit=async e=>{e.preventDefault();hideNotice();try{const out=await api("/api/customer/login","POST",formData(login));showProfile(out.customer)}catch(err){notice(err.message)}};
profileForm.onsubmit=async e=>{e.preventDefault();try{const d=formData(profileForm);delete d.phone;const out=await api("/api/customer/profile","PUT",d);showProfile(out.customer);notice("Profile saved.")}catch(err){notice(err.message)}};
$("logout").onclick=async()=>{await api("/api/customer/logout","POST",{});profile.classList.add("hidden");auth.classList.remove("hidden");switchMode("login")};
(async()=>{try{const d=await api("/api/customer/me");showProfile(d.customer)}catch(_){}})();