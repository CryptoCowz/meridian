"""python3 -m harness {fixtures, serve, test, evidence}"""
import argparse, json, sys
from pathlib import Path
from .api import make_server
from .fixtures import generate, ROOT

def main():
    parser=argparse.ArgumentParser(prog='python3 -m harness',description='Private synthetic iManage integration-test harness')
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('fixtures',help='Regenerate fictional PDF, DOCX and XLSX fixtures')
    serve=sub.add_parser('serve',help='Start the loopback-only private dashboard')
    serve.add_argument('--port',type=int,default=8099)
    sub.add_parser('test',help='Run all four local acceptance stages')
    sub.add_parser('evidence',help='Run stages and save JSON and text evidence')
    args=parser.parse_args()
    if args.command=='fixtures':
        result=generate();print(json.dumps({k:result[k] for k in ['synthetic','documents','versions','unique_documents']},indent=2));return
    if args.command=='serve':
        server=make_server(args.port)
        print('PRIVATE / SYNTHETIC / NO LIVE CONNECTION',flush=True)
        print('Dashboard: http://127.0.0.1:'+str(server.server_port)+'/',flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
        finally:server.shutdown();server.server_close()
        return
    from .stages import run_all
    result=run_all()
    output=ROOT/'verification';output.mkdir(exist_ok=True)
    (output/'private-test-results.json').write_text(json.dumps(result,indent=2)+'\n')
    text='PRIVATE LOCAL SYNTHETIC HARNESS\nPASS '+str(result['passed'])+' / '+str(result['total'])+'\n\n'+''.join(('PASS' if c['passed'] else 'FAIL')+' | '+c['name']+' | '+c['detail']+'\n' for c in result['checks'])
    (output/'private-test-results.log').write_text(text)
    print('Evidence:',output/'private-test-results.json');print(text)
    sys.exit(0 if result['failed']==0 else 1)

if __name__=='__main__':main()
