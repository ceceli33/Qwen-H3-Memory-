from ek import *
if __name__=='__main__':
    yontemler()
    aa.ortam=yeni
    if sys.argv[1]=='egitim':
        aa.uret(range(111500,111512),'yeg')
        aa.uret(range(111600,111608),'ysec')
    elif sys.argv[1]=='sinama':
        assert (BASE/'EK_KILIT.json').exists()
        aa.uret(range(111700,111724),'yson')

