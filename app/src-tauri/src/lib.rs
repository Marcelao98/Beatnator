// O app de desktop do Beatnator: liga o servidor Node (app/servidor/servidor.mjs, que serve a tela, a estante, as faixas
// e a ponte de IA) e abre a janela nele. Ao fechar, desliga o servidor. O app trabalha na pasta do repositório
// (motor/, musicas/, saida/): a que existia quando foi compilado, ou a de BEATNATOR_RAIZ.
use std::fs;
use std::net::TcpStream;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::time::{Duration, Instant};
use tauri::{Manager, RunEvent, WebviewUrl, WebviewWindowBuilder};

const PORTA: u16 = 5190;

#[derive(Default)]
struct Servidor(Mutex<Option<Child>>);

fn raiz() -> PathBuf {
    let p = std::env::var("BEATNATOR_RAIZ").map(PathBuf::from).unwrap_or_else(|_| PathBuf::from(concat!(env!("CARGO_MANIFEST_DIR"), "/../..")));
    p.canonicalize().unwrap_or(p)
}

/// Aberto pelo menu do sistema, o app herda um PATH curto: soma os lugares onde o Node e os agentes costumam morar.
fn path_ampliado(casa: &Path) -> String {
    let mut dirs: Vec<PathBuf> = [".local/bin", ".npm-global/bin", ".bun/bin", ".volta/bin", ".cargo/bin"].iter().map(|d| casa.join(d)).collect();
    if let Ok(nvm) = fs::read_dir(casa.join(".nvm/versions/node")) {
        let mut v: Vec<PathBuf> = nvm.flatten().map(|e| e.path().join("bin")).collect();
        v.sort();
        dirs.extend(v.into_iter().rev());
    }
    dirs.extend(["/usr/local/bin", "/usr/bin", "/bin"].iter().map(PathBuf::from));
    let mut partes: Vec<String> = std::env::var("PATH").unwrap_or_default().split(':').filter(|s| !s.is_empty()).map(String::from).collect();
    for d in dirs {
        let s = d.to_string_lossy().into_owned();
        if !partes.contains(&s) { partes.push(s); }
    }
    partes.join(":")
}

fn ligar() -> Result<Child, String> {
    let casa = std::env::home_dir().ok_or("não achei a pasta pessoal")?;
    let path = path_ampliado(&casa);
    let node = path.split(':').map(|d| Path::new(d).join("node")).find(|p| p.is_file()).ok_or("Preciso do Node.js 22 ou mais novo (nodejs.org).")?;
    let raiz = raiz();
    let script = raiz.join("app/servidor/servidor.mjs");
    if !script.is_file() { return Err(format!("Não achei o Beatnator em {} (defina BEATNATOR_RAIZ).", raiz.display())); }
    if TcpStream::connect(("127.0.0.1", PORTA)).is_ok() { return Err(format!("A porta {PORTA} já está em uso: o Beatnator já está aberto?")); }
    let base = casa.join(".beatnator");
    fs::create_dir_all(&base).map_err(|e| e.to_string())?;
    let log = fs::File::create(base.join("app.log")).map_err(|e| e.to_string())?;
    let mut filho = Command::new(node)
        .arg("--disable-warning=ExperimentalWarning").arg(&script)
        .env("PATH", &path).env("BEATNATOR_RAIZ", &raiz).env("BEATNATOR_PORTA", PORTA.to_string())
        .stdin(Stdio::null()).stdout(log.try_clone().map_err(|e| e.to_string())?).stderr(log)
        .spawn().map_err(|e| format!("não consegui iniciar o servidor: {e}"))?;
    let inicio = Instant::now();
    while TcpStream::connect(("127.0.0.1", PORTA)).is_err() {
        if inicio.elapsed() > Duration::from_secs(12) || matches!(filho.try_wait(), Ok(Some(_))) {
            parar(&mut filho);
            return Err("O servidor do Beatnator não iniciou. Detalhes em ~/.beatnator/app.log".into());
        }
        std::thread::sleep(Duration::from_millis(120));
    }
    Ok(filho)
}

fn parar(filho: &mut Child) {
    #[cfg(unix)]
    { let _ = Command::new("kill").arg("-TERM").arg(filho.id().to_string()).status(); }   // TERM: o servidor desliga a ponte de IA antes de sair
    let inicio = Instant::now();
    while inicio.elapsed() < Duration::from_secs(3) {
        if matches!(filho.try_wait(), Ok(Some(_))) { return; }
        std::thread::sleep(Duration::from_millis(60));
    }
    let _ = filho.kill();
    let _ = filho.wait();
}

fn pagina_de_erro(msg: &str) -> String {
    let txt: String = msg.chars().map(|c| match c { '<' => "&lt;".into(), '&' => "&amp;".into(), c => c.to_string() }).collect();
    let html = format!("<body style='background:#070a17;color:#d6e0ff;font:18px sans-serif;padding:48px'><h1 style='color:#ffc46b'>O Beatnator não abriu</h1><p>{txt}</p>");
    let mut url = String::from("data:text/html;charset=utf-8,");
    for b in html.bytes() { if b.is_ascii_alphanumeric() { url.push(b as char) } else { url.push_str(&format!("%{b:02X}")) } }
    url
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .manage(Servidor::default())
        .setup(|app| {
            let url = match ligar() {
                Ok(filho) => { *app.state::<Servidor>().0.lock().unwrap() = Some(filho); format!("http://127.0.0.1:{PORTA}/") }
                Err(e) => pagina_de_erro(&e),
            };
            WebviewWindowBuilder::new(app, "main", WebviewUrl::External(url.parse().map_err(|e| format!("endereço inválido: {e}"))?))
                .title("Beatnator").inner_size(1500.0, 920.0).min_inner_size(900.0, 620.0).build()?;
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("erro ao iniciar o Beatnator")
        .run(|app, evento| {
            if let RunEvent::Exit = evento {
                if let Some(mut filho) = app.state::<Servidor>().0.lock().unwrap().take() { parar(&mut filho); }
            }
        });
}
