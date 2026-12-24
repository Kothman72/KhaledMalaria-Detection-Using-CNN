import { useEffect, useState } from 'react'
import {
  Activity, ArrowDown, ArrowRight, ArrowUpRight, BookOpen, Bug,
  ChevronDown, CircleAlert, ClipboardList, ExternalLink, Globe2, HeartPulse,
  House, Info, Microscope, Pill, ShieldCheck, Sparkles, Stethoscope, Syringe,
} from 'lucide-react'
import './App.css'

const navigation = [
  ['Overview', 'overview', House],
  ['About malaria', 'about', Info],
  ['Symptoms', 'symptoms', Activity],
  ['Diagnosis', 'diagnosis', Microscope],
  ['Treatment', 'treatment', Pill],
  ['Prevention', 'prevention', ShieldCheck],
  ['Risk assessment', 'risk', ClipboardList],
  ['Global statistics', 'statistics', Globe2],
  ['Resources', 'resources', BookOpen],
]

const quickLinks = [
  { title: 'Know the symptoms', description: 'Recognize the signs early', icon: Activity, color: 'blue', href: '#symptoms' },
  { title: 'Prevent malaria', description: 'Small steps, big protection', icon: ShieldCheck, color: 'green', href: '#prevention' },
  { title: 'Testing & diagnosis', description: 'Understand your options', icon: Microscope, color: 'purple', href: '#diagnosis' },
  { title: 'Explore the data', description: 'See the global picture', icon: Globe2, color: 'orange', href: '#statistics' },
]

const faqs = [
  ['Can malaria spread from person to person?', 'Malaria is usually spread through the bite of an infected female Anopheles mosquito, not through casual contact. Rarely, transmission can occur through blood transfusion, shared needles, or from mother to child.'],
  ['When do symptoms appear?', 'Symptoms usually begin 10–15 days after an infective bite, but some infections can appear later. Tell a healthcare professional about any travel to a malaria-risk area, even if it was months ago.'],
  ['Is malaria preventable?', 'Yes. Insecticide-treated nets, repellents, protective clothing, and appropriate preventive medicines for travelers can reduce risk. WHO-recommended vaccines are also used for eligible children in certain settings; they complement other prevention measures.'],
  ['Can malaria be cured?', 'Malaria is treatable and can be cured with appropriate medicines. The treatment depends on the parasite species, severity, location of infection, and individual circumstances. Prompt testing and care are important.'],
]

function SectionHeading({ eyebrow, title, description }) {
  return <div className="section-heading"><div><span className="eyebrow">{eyebrow}</span><h2>{title}</h2>{description && <p>{description}</p>}</div></div>
}

function App() {
  const [statistics, setStatistics] = useState(null)
  const [statsError, setStatsError] = useState(false)
  const [selectedRegion, setSelectedRegion] = useState('Africa')
  const [answers, setAnswers] = useState({ area: '', bite: '', symptoms: '', vulnerable: '' })
  const [showResult, setShowResult] = useState(false)
  const africaShare = statistics?.regions.find((region) => region.name === 'WHO African Region')?.cases_percent

  useEffect(() => {
    const controller = new AbortController()
    fetch(`${import.meta.env.VITE_API_BASE_URL || ''}/api/statistics`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error('Statistics unavailable')
        return response.json()
      })
      .then(setStatistics)
      .catch((error) => { if (error.name !== 'AbortError') setStatsError(true) })
    return () => controller.abort()
  }, [])

  const updateAnswer = (event) => {
    setAnswers({ ...answers, [event.target.name]: event.target.value })
    setShowResult(false)
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#overview" aria-label="MalariaCare home">
          <span className="brand-mark"><HeartPulse size={23} strokeWidth={2.2} /></span>
          <span>malaria<span className="brand-accent">care</span><small>KNOWLEDGE FOR HEALTH</small></span>
        </a>
        <div className="side-label">YOUR GUIDE</div>
        <nav className="side-nav" aria-label="Main navigation">
          {navigation.map(([label, id, Icon], index) => <a key={id} href={`#${id}`} className={index === 0 ? 'active' : ''}><Icon size={18} /><span>{label}</span>{index === 0 && <span className="active-dot" />}</a>)}
        </nav>
        <div className="sidebar-bottom">
          <div className="side-help-icon"><HeartPulse size={20} /></div>
          <strong>Knowledge saves lives.</strong>
          <p>Learn the facts. Share the knowledge. Make a difference.</p>
          <a href="#resources">Explore resources <ArrowRight size={14} /></a>
        </div>
        <div className="side-footer"><span className="status-dot" /> An educational resource</div>
      </aside>

      <main className="main" id="overview">
        <header className="topbar">
          <div><span className="breadcrumb">PAGES</span><span className="slash">/</span><strong>Overview</strong></div>
          <a className="top-resource" href="#resources"><BookOpen size={16} /> <span>Resource center</span> <ArrowUpRight size={15} /></a>
        </header>

        <div className="content">
          <div className="welcome-row">
            <div><div className="welcome-kicker"><span /> YOUR MALARIA AWARENESS HUB</div><h1>Better knowledge. <span>Better health.</span></h1><p>Clear, reliable information to help you understand and prevent malaria.</p></div>
            <div className="welcome-badge"><span><Sparkles size={16} /></span> LEARN. PREVENT. PROTECT.</div>
          </div>

          <section className="hero" aria-labelledby="hero-title">
            <div className="hero-art" aria-hidden="true"><div className="art-ring ring-one" /><div className="art-ring ring-two" /><div className="art-cross">✳</div><div className="art-leaf leaf-one" /><div className="art-leaf leaf-two" /><div className="art-leaf leaf-three" /><div className="art-shield"><ShieldCheck size={86} strokeWidth={1.1} /></div><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" /></div>
            <div className="hero-content"><div className="hero-tag"><span /> MALARIA AWARENESS STARTS HERE</div><h2 id="hero-title">A little knowledge<br /><em>goes a long way.</em></h2><p>Malaria is preventable and treatable. Together, we can make informed choices and protect the people we care about.</p><div className="hero-actions"><a className="button button-white" href="#about">Discover malaria <ArrowRight size={16} /></a><a className="hero-secondary" href="#prevention">Explore prevention <ArrowRight size={15} /></a></div></div>
            <div className="hero-note"><span className="hero-note-icon"><HeartPulse size={19} /></span><span><strong>Awareness matters</strong><small>Every step towards prevention counts.</small></span></div>
          </section>

          <div className="section-title-row"><div><span className="eyebrow">START HERE</span><h2>Explore the essentials</h2><p>Everything you need to know, all in one place.</p></div><a className="text-link" href="#about">View all topics <ArrowRight size={15} /></a></div>
          <div className="quick-grid">{quickLinks.map(({ title, description, icon: Icon, color, href }) => <a className="quick-card" href={href} key={title}><div className={`quick-icon ${color}`}><Icon size={21} /></div><ArrowUpRight className="quick-arrow" size={17} /><strong>{title}</strong><span>{description}</span></a>)}</div>

          <div className="dashboard-grid">
            <section className="panel impact-panel" id="statistics">
              <div className="panel-heading"><div><span className="eyebrow">THE BIG PICTURE</span><h2>Malaria around the world</h2><p>A closer look at the global impact of malaria.</p></div><span className="panel-icon"><Globe2 size={19} /></span></div>
              {statistics ? <><div className="stats-row"><div><span className="stat-label">ESTIMATED CASES</span><strong>{statistics.global.cases_millions}M</strong><small>worldwide in {statistics.year}</small></div><div><span className="stat-label">ESTIMATED DEATHS</span><strong>{(statistics.global.deaths / 1000).toLocaleString()}K</strong><small>worldwide in {statistics.year}</small></div><div><span className="stat-label">AFRICAN REGION</span><strong>{africaShare ?? '—'}{africaShare != null && <span>%</span>}</strong><small>of global cases in {statistics.year}</small></div></div>
                {africaShare != null && <div className="distribution"><div className="distribution-top"><div><strong>Where is malaria most prevalent?</strong><p>Share of estimated global cases, {statistics.year}</p></div><span className="year-pill">{statistics.year} DATA</span></div><div className="distribution-body"><div className="donut" style={{ background: `conic-gradient(#31ae93 0 ${africaShare}%, #d9ece7 ${africaShare}% 100%)` }} role="img" aria-label={`WHO African Region ${africaShare} percent; rest of world ${100 - africaShare} percent`}><div><Globe2 size={22} /><strong>Global</strong><small>case distribution</small></div></div><div className="legend"><button className={selectedRegion === 'Africa' ? 'selected' : ''} aria-pressed={selectedRegion === 'Africa'} onClick={() => setSelectedRegion('Africa')}><span className="legend-dot africa" /><span>WHO African Region<small>{selectedRegion === 'Africa' ? 'Regional share of global cases' : 'Select to explore'}</small></span><strong>{africaShare}%</strong></button><button className={selectedRegion === 'Other' ? 'selected' : ''} aria-pressed={selectedRegion === 'Other'} onClick={() => setSelectedRegion('Other')}><span className="legend-dot other" /><span>Rest of the world<small>{selectedRegion === 'Other' ? 'All other WHO regions combined' : 'Select to explore'}</small></span><strong>{100 - africaShare}%</strong></button></div></div><div className="map-view"><div><strong>Explore by region</strong><p>Illustrative map · select a marker</p></div><div className="map-graphic"><svg viewBox="0 0 360 135" aria-hidden="true"><path d="M22 30 37 17 74 13 96 24 105 40 95 50 80 50 72 61 59 58 51 48 35 48 27 41 13 40Z M75 65 93 66 103 77 101 92 92 107 84 124 78 114 75 98 68 85Z M153 30 165 24 175 28 184 25 192 34 185 40 167 39 160 45 150 40Z M160 50 179 43 198 47 211 61 204 80 194 92 186 112 176 108 171 91 161 78 151 64Z M192 28 216 18 250 21 265 16 302 22 326 32 338 44 322 51 301 48 293 58 279 54 268 62 250 54 239 62 226 48 208 48 197 39Z M285 93 303 85 322 91 332 106 321 113 299 110 287 104Z" fill="#d5e8e1" /><path d="M160 50 179 43 198 47 211 61 204 80 194 92 186 112 176 108 171 91 161 78 151 64Z" fill="#86cdb6" /></svg><button className={`map-marker map-africa ${selectedRegion === 'Africa' ? 'selected' : ''}`} aria-label="Show WHO African Region" aria-pressed={selectedRegion === 'Africa'} onClick={() => setSelectedRegion('Africa')} /><button className={`map-marker map-other ${selectedRegion === 'Other' ? 'selected' : ''}`} aria-label="Show rest of world" aria-pressed={selectedRegion === 'Other'} onClick={() => setSelectedRegion('Other')} /></div><p className="map-caption">{selectedRegion === 'Africa' ? `WHO African Region: ${africaShare}% of estimated cases` : `Other WHO regions combined: ${100 - africaShare}% of estimated cases`}</p></div></div>}
                <div className="mortality-note"><strong>52.4 deaths per 100,000 people at risk</strong><span>Estimated malaria mortality rate in the WHO African Region in 2023. <a href="https://www.who.int/news/item/11-12-2024-reinvigorated-global-efforts-needed-to-curb-rising-malaria-threat" target="_blank" rel="noreferrer">WHO source <ExternalLink size={11} /></a></span></div>
                <div className="source">Source: <a href={statistics.source_url} target="_blank" rel="noreferrer">{statistics.source} <ExternalLink size={12} /></a> · Estimates, not real-time data</div></> : <div className="stats-loading" role="status">{statsError ? 'Statistics are currently unavailable. Please try again later.' : 'Loading global statistics…'}</div>}
            </section>

            <section className="panel awareness-panel">
              <div className="panel-heading"><div><span className="eyebrow">GOOD TO KNOW</span><h2>Malaria at a glance</h2><p>The essentials, made simple.</p></div><span className="panel-icon green-icon"><Sparkles size={19} /></span></div>
              <div className="fact-list"><div><span className="fact-icon blue"><Bug size={19} /></span><p><strong>Spread by mosquitoes</strong><small>Through bites from infected female Anopheles mosquitoes.</small></p></div><div><span className="fact-icon green"><ShieldCheck size={19} /></span><p><strong>Preventable</strong><small>Simple protective measures can make a real difference.</small></p></div><div><span className="fact-icon purple"><Stethoscope size={19} /></span><p><strong>Treatable</strong><small>Early testing and the right treatment can save lives.</small></p></div></div>
              <div className="awareness-callout"><span><CircleAlert size={18} /></span><p><strong>Fever after travel?</strong><small>Seek medical care promptly and tell your provider where you traveled.</small></p></div>
              <a className="text-link" href="#about">Learn more about malaria <ArrowRight size={15} /></a>
            </section>
          </div>

          <section className="learn-section" id="about"><SectionHeading eyebrow="UNDERSTAND MALARIA" title="The facts make a difference" description="A foundation for informed decisions and healthier communities." /><div className="info-grid">
            <article className="info-card"><span className="quick-icon blue"><Info size={21} /></span><h3>What is malaria?</h3><p>Malaria is a potentially life-threatening disease caused by Plasmodium parasites. It is not caused by a virus or bacteria. It is most common in tropical and subtropical areas.</p></article>
            <article className="info-card"><span className="quick-icon green"><Bug size={21} /></span><h3>How does it spread?</h3><p>Most infections occur when an infected female Anopheles mosquito bites a person. Malaria does not spread through everyday contact such as sharing food or a handshake.</p></article>
            <article className="info-card"><span className="quick-icon purple"><Activity size={21} /></span><h3>Parasite species</h3><p>Five species infect humans: <i>P. falciparum</i>, <i>P. vivax</i>, <i>P. malariae</i>, <i>P. ovale</i>, and <i>P. knowlesi</i>. <i>P. falciparum</i> is especially dangerous; <i>P. vivax</i> and <i>P. ovale</i> can cause relapses.</p></article>
          </div></section>

          <section className="learn-section" id="symptoms"><SectionHeading eyebrow="RECOGNIZE THE SIGNS" title="Symptoms to look out for" description="Symptoms can be mild at first, but malaria can become severe quickly." /><div className="two-column"><article className="info-card"><span className="quick-icon blue"><Activity size={21} /></span><h3>Common symptoms</h3><p>Fever, chills, headache, muscle aches, fatigue, nausea, and vomiting can occur. Symptoms often begin 10–15 days after an infective bite, but may appear later.</p></article><article className="info-card alert-card"><span className="quick-icon orange"><CircleAlert size={21} /></span><h3>Severe warning signs</h3><p>Confusion, seizures, difficulty breathing, extreme weakness, dark or bloody urine, jaundice, or abnormal bleeding require urgent medical attention. Severe malaria is a medical emergency.</p></article></div><div className="notice"><CircleAlert size={19} /><span>If you have a fever and have been in a malaria-risk area, seek medical care promptly and mention your travel history. Do not wait for severe symptoms.</span></div></section>

          <section className="learn-section" id="diagnosis"><SectionHeading eyebrow="EARLY ACTION MATTERS" title="Testing & diagnosis" description="Testing is the only way to confirm a malaria infection." /><div className="two-column"><article className="info-card"><span className="quick-icon blue"><Microscope size={21} /></span><h3>Blood smear microscopy</h3><p>A trained professional examines a blood sample under a microscope to detect parasites, identify the species, and measure parasite levels. Repeat testing may be needed if malaria is still suspected.</p></article><article className="info-card"><span className="quick-icon green"><ClipboardList size={21} /></span><h3>Rapid diagnostic tests</h3><p>Rapid diagnostic tests detect malaria antigens in a blood sample and can provide results quickly. A healthcare professional may use microscopy or additional tests to confirm and guide care.</p></article></div></section>

          <section className="learn-section" id="treatment"><SectionHeading eyebrow="GETTING THE RIGHT CARE" title="Malaria is treatable" description="Prompt diagnosis and appropriate treatment are essential." /><div className="wide-card"><span className="quick-icon purple"><Pill size={22} /></span><div><h3>Treatment depends on the individual</h3><p>Healthcare professionals choose antimalarial medicines based on the parasite species, severity, where the infection was acquired, pregnancy status, and other factors. Artemisinin-based combination therapies are commonly used for uncomplicated <i>P. falciparum</i> malaria. Severe malaria requires urgent hospital care and injectable treatment. Some species require additional treatment to prevent relapse. Never self-treat or delay seeking care.</p></div></div></section>

          <section className="learn-section" id="prevention"><SectionHeading eyebrow="PROTECT YOURSELF" title="Prevention is powerful" description="Combining protective measures offers the best defense." /><div className="info-grid prevention-grid"><article className="info-card"><span className="quick-icon green"><ShieldCheck size={21} /></span><h3>Sleep under a net</h3><p>Use an insecticide-treated bed net, especially where mosquitoes bite at night. Check for holes and tuck it in properly.</p></article><article className="info-card"><span className="quick-icon blue"><Bug size={21} /></span><h3>Avoid mosquito bites</h3><p>Use an appropriate insect repellent, wear long sleeves and trousers, and use screens or air conditioning where possible.</p></article><article className="info-card"><span className="quick-icon purple"><Syringe size={21} /></span><h3>Vaccines & medicines</h3><p>WHO recommends malaria vaccines for eligible children in certain endemic settings. Travelers should ask a clinician about preventive medicines before travel. Neither replaces bite prevention.</p></article></div></section>

          <section className="learn-section" id="risk"><SectionHeading eyebrow="A MOMENT TO REFLECT" title="Understand your exposure" description="A short educational check-in to help you prepare for a conversation with a health professional." /><div className="risk-card"><div className="risk-intro"><span className="quick-icon blue"><ClipboardList size={22} /></span><div><h3>Malaria exposure check</h3><p>This is not a diagnosis or a substitute for medical advice. Your answers stay in your browser and are not saved or sent to the server.</p></div></div><form onSubmit={(event) => { event.preventDefault(); setShowResult(true) }}><div className="question-grid">{[
            ['area', 'Have you lived in or traveled to an area where malaria occurs?'],
            ['bite', 'Have you had mosquito bites or slept without bite protection there?'],
            ['symptoms', 'Have you had fever, chills, headache, or flu-like symptoms?'],
            ['vulnerable', 'Are you pregnant, or is this about a young child?'],
          ].map(([name, question]) => <fieldset key={name}><legend>{question}</legend><div className="radio-options"><label><input required type="radio" name={name} value="yes" checked={answers[name] === 'yes'} onChange={updateAnswer} /> Yes</label><label><input type="radio" name={name} value="no" checked={answers[name] === 'no'} onChange={updateAnswer} /> No</label><label><input type="radio" name={name} value="unsure" checked={answers[name] === 'unsure'} onChange={updateAnswer} /> Unsure</label></div></fieldset>)}</div><button className="button button-primary" type="submit">See guidance <ArrowRight size={16} /></button></form>{showResult && <div className="risk-result" role="status"><strong>Your next step</strong><p>{answers.area !== 'no' && answers.symptoms !== 'no' ? 'If you have symptoms and may have been in a malaria-risk area, seek medical care promptly and tell the clinician about your travel or residence.' : 'Discuss any possible exposure, upcoming travel, or concerns with a healthcare professional. A questionnaire cannot rule malaria in or out.'} {answers.vulnerable !== 'no' ? 'Pregnant people and young children are at increased risk of severe illness, so seek advice promptly.' : ''}</p><p>If you have severe symptoms such as confusion, seizures, or difficulty breathing, seek emergency care immediately.</p></div>}</div></section>

          <section className="learn-section" id="resources"><SectionHeading eyebrow="KEEP LEARNING" title="Trusted information, within reach" description="Explore answers and guidance from leading public health organizations." /><div className="resources-grid"><div className="faq-list">{faqs.map(([question, answer]) => <details key={question}><summary>{question}<ChevronDown size={18} /></summary><p>{answer}</p></details>)}</div><div className="resource-card"><span className="quick-icon green"><BookOpen size={21} /></span><h3>Go to the source</h3><p>Find more detailed guidance, travel advice, and the latest global data.</p><a href="https://www.who.int/news-room/fact-sheets/detail/malaria" target="_blank" rel="noreferrer">WHO malaria fact sheet <ArrowUpRight size={16} /></a><a href="https://www.who.int/teams/global-malaria-programme/guidelines-for-malaria" target="_blank" rel="noreferrer">WHO malaria guidelines <ArrowUpRight size={16} /></a><a href="https://www.cdc.gov/malaria/" target="_blank" rel="noreferrer">CDC malaria resources <ArrowUpRight size={16} /></a><a href="https://www.cdc.gov/malaria/travelers/index.html" target="_blank" rel="noreferrer">CDC traveler information <ArrowUpRight size={16} /></a></div></div></section>
          <footer><div><span className="footer-mark"><HeartPulse size={17} /></span><strong>malariacare</strong><span>Knowledge for healthier communities.</span></div><p>For educational purposes only. This site does not provide medical advice, diagnosis, or treatment.</p><a href="#overview">Back to top <ArrowDown size={14} /></a></footer>
        </div>
      </main>
      <nav className="mobile-nav" aria-label="Quick navigation"><a href="#overview"><House size={18} />Home</a><a href="#symptoms"><Activity size={18} />Symptoms</a><a href="#prevention"><ShieldCheck size={18} />Prevent</a><a href="#risk"><ClipboardList size={18} />Risk check</a><a href="#resources"><BookOpen size={18} />Resources</a></nav>
    </div>
  )
}

export default App
