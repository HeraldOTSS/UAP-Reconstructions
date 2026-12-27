import numpy as np
def locate(f,width):
    # strongest short bright horizontal line relative to rows three pixels above/below
    a=f.astype(float)
    b=a[195:330]-(a[192:327]+a[198:333])/2
    s=np.cumsum(b,axis=1)
    q=(s[:,width:]-s[:,:-width])/width
    q[:25,925:]=0
    q[:,:350]=0
    q[:,1255-width:]=0
    y,x=np.unravel_index(q.argmax(),q.shape)
    return int(x+1+width//2),int(y+195),round(float(q.max()),2)
