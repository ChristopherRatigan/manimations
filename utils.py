from manim import *
import numpy as np
from scipy.stats import norm
from scipy.spatial import ConvexHull
import pandas as pd

def binormal(t,m_N,s_N,m_P,s_P):
    """Return the ROC point corresponding to
    a binormal model with means m_N and m_P,
    standard deviations s_N and s_P,
    and cutoff threshold t."""
    return (1-norm.cdf(t,loc=m_N,scale=s_N),1-norm.cdf(t,loc=m_P,scale=s_P))

def get_left_endpoint(pnt,T,threeD=False):
    """Gets the left endpoint of the isoperformance segment
    through pnt with aggregate cost paraemter T"""
    h,k=pnt[0],pnt[1]
    if(T==0): #horizontal
        return (0,k,0)
    if(T==1): #vertical
        if(threeD==False):
            return (h,0,0)
        else:
            return (h,0,1)
    if(k-(T/(1-T))*h>=0):
        if(threeD==False):
            return (0,k-(T/(1-T))*h,0)
        else:
            return (0,k-(T/(1-T))*h,T)
    else:
        if(threeD==False):
            return (h-((1-T)/T)*k,0,0)
        else:
            return (h-((1-T)/T)*k,0,T)


    
def get_right_endpoint(pnt,T, threeD=False):
    """Get the right endpoint of the isoperformance line in ROC space through a given pnt
    with cost parameter T.  If threeD is set to true, the right endpoint is returned
    as a point with z coordinate T rather than the default of 0."""
    h,k=pnt[0],pnt[1]
    if(T==0): #horizontal
        return (1,k,0)
    if(T==1): #vertical
        if(threeD==False):
            return (h,1,0)
        else:
            return (h,1,1)
    if(((1-T)/T)*(1-k)+h<=1):
        if(threeD==False):
            return (((1-T)/T)*(1-k)+h,1,0)
        else:
            return (((1-T)/T)*(1-k)+h,1,T)
    else:
        if(threeD==False):
            return (1,(T/(1-T))*(1-h)+k,0)
        else:
            return (1,(T/(1-T))*(1-h)+k,T)
        
def cost(pnt,T):
    """Utility function to calculate the cost of a point pnt=[fpr, tpr] with aggregate cost parameter T."""
    return pnt[0]*T+(1-pnt[1])*(1-T)

def get_best_pnt(roc_curve,T,threeD=False):
    """Given an roc curve and a fixed cost parameter T, find the lowest cost point on the roc curve."""
    df=pd.DataFrame( roc_curve,columns=["fpr","tpr","z"])
    df.to_csv()
    df['cost']=df["fpr"]*T+(1-df["tpr"])*(1-T)
    if(threeD==True):
        df["z"]=T
    return df[df["cost"]==min(df["cost"])][["fpr","tpr","z"]].values[0]

def vert_seg(roc_curve,prev,next,idx):
    """Utility function to plot the vertical singularities of an roc surface.
    Arguments: 
    roc_curve: an roc_curve as a pandas DataFrame.
    prev: The previous point on the curve.
    next: The next point on the curve.
    idx: The row index of the current point"""
    t_range=[0,1]
    h,k=roc_curve.iloc[idx,0],roc_curve.iloc[idx,1]
    x0,y0=prev.iloc[idx,0],prev.iloc[idx,1]
    x1,y1=next.iloc[idx,0],next.iloc[idx,1]
    if(not (np.isnan(x0))):
        t_range[0]=(y0-k)/(y0-k+x0-h)
    if(not np.isnan(x1)):
        t_range[1]=(y1-k)/(y1-k+x1-h)
    return t_range
    


def get_vertical_segments(roc_curve,axes):
    """Function to find the vertical singularities of
    the roc surface associated to an roc curve."""
    prev=roc_curve.shift(1).reset_index(drop=True)
    next=roc_curve.shift(-1).reset_index(drop=True)
    res = VGroup()
    for i in range(roc_curve.shape[0]):
        t_range=vert_seg(roc_curve,prev,next,i)
        res.add(Line3D(start=axes.c2p([roc_curve["fpr"][i],roc_curve["tpr"][i],t_range[0]]),
                       end=axes.c2p([roc_curve["fpr"][i],roc_curve["tpr"][i],t_range[1]]),
                       color=WHITE,
                       thickness=0.1
                       )
        )
    return res

def get_isoperformance_line_from_curve(axes,roc_curve,T,threeD=False):
    """Get the best performing isoperformance line associated
    to an roc curve.
    Arguments:
    axes: manim Axes object to coordinatize points.
    roc_curve: the roc curve as a pandas DataFrame
    T: the cost parameter.
    Returns:
    A VGroup consisting of
    - The isoperformance line as a DashedLine
    - The left endpoint of the isoperformance line as a Dot.
    - The right endpoint of the isoperformance line as a Dot.
    - The operating point on the curve as a Dot."""
    result = VGroup()
    pnt=get_best_pnt(roc_curve,T,threeD=True)
    left=get_left_endpoint(pnt,T,threeD=True)
    right=get_right_endpoint(pnt,T,threeD=True)
    line = DashedLine(
        start=axes.c2p(left),
        end=axes.c2p(right)
    )
    result.add(line)
    if(threeD==False):
        result.add(Dot(axes.c2p(left),color=BLUE))
        result.add(Dot(axes.c2p(right),color=BLUE))
        result.add(Dot(axes.c2p(pnt),color=BLUE))
    else:
        result.add(Dot3D(axes.c2p(left),color=BLUE))
        result.add(Dot3D(axes.c2p(right),color=BLUE))
        result.add(Dot3D(axes.c2p(pnt),color=BLUE))
        result.add(get_vertical_segments(roc_curve,axes))
    return result

def get_triangles_from_curve(roc_curve,t_low,t_high):
    """
    Divides the domain of an roc surface associate to an roc curve into triangles.
    ---
    Since roc surfaces trace out the path of a line rotating through space, their
    natural coordinate system is triangular rather than rectangular. This utility
    function divides roc space into a triangular domains for plotting.

    Argument:
    roc_curve: An roc curve oriented from (1,1) to (0,0) (corresponding to orientingg from t=0 to t=1).
    t_range: an interval of possible values for the cost parameter t.
    """
    res=[]
    for i in range(roc_curve.shape[0]):
        bad=np.array([roc_curve[i][0],roc_curve[i][1],0])
        if(i==0):
            next=np.array([roc_curve[i+1][0],roc_curve[i+1][1]])
            prev=np.array([0,bad[1],0])
        elif(i==len(roc_curve[:,0])-1):
            prev = np.array([roc_curve[i-1][0],roc_curve[i-1][1]])
            next=np.array([0,1,0])
        else:
            next=np.array([roc_curve[i+1][0],roc_curve[i+1][1]])
            prev = np.array([roc_curve[i-1][0],roc_curve[i-1][1]])
        t_lower=(prev[1]-bad[1])/(prev[1]-bad[1]+prev[0]-bad[0])
        t_upper=(next[1]-bad[1])/(next[1]-bad[1]+next[0]-bad[0])

        if(bad[0]==0):
            tri=[(
                bad,
                np.array(get_right_endpoint(bad,max(t_lower,t_low))),
                np.array(get_right_endpoint(bad,min(t_upper,t_high)))
            )]
        elif(bad[1]==1):
            tri=[(
                bad,
                np.array(get_left_endpoint(bad,max(t_lower,t_low))),
                np.array(get_left_endpoint(bad,min(t_upper,t_high)))
            )]
        else:
            tri=[(
                bad,
                np.array(get_right_endpoint(bad,max(t_lower,t_low))),
                np.array(get_right_endpoint(bad,min(t_upper,t_high)))
            ),
            (
                bad,
                np.array(get_left_endpoint(bad,max(t_lower,t_low))),
                np.array(get_left_endpoint(bad,min(t_upper,t_high)))
            )]
        for triangle in tri:
            res.append(triangle)
    return res

def subdivide_tri(bad,good1,good2,eps=0.05):
    """Given a triangular domain containing a singularity at one of the corners.
    Create a list of three triangles covering a trapezoid that approaches the
    singularity, but avoids it.
    Arguments:
    bad: The singularity point to be avoided.
    good1, good2: The other two points on the triangle
    eps: Parameter controlling how close to get to the singularity. Set close to 0 with a default of 0.005."""
    res=[]
    res.append((good1,(good1+good2)/2,(1-eps)*bad+eps*good1))
    res.append((good2,(good1+good2)/2,(1-eps)*bad+eps*good2))
    res.append((((1-eps)*bad+eps*good2),(good1+good2)/2,(1-eps)*bad+eps*good1))
    return res

def uv_to_tri(u,v,tri):
    """Convert from triangular (i.e. simplicial) coordinates to cartesian coordinates
    for plotting.
    Arguments:
    u, v: triangular coordinates parameterizing a point as a weighted sum of the vertices.
    tri: A triangle specified as a list of arrays representing the vertices in cartesian coordinates.
    """
    return np.array(u*tri[0]+(1-u)*v*tri[1]+(1-u)*(1-v)*tri[2])

def roc_surface(pnt,pivot):
    """
    Calculates the value of the roc surface associated to an operating point at another given point.
    Arguments:
    pnt: the roc point on which to evaluate the surface.
    pivot: the point in ROC space defining the surface. It is the point which the surface pivots around.
    """
    x,y=pnt[0],pnt[1]
    h,k=pivot[0],pivot[1]
    return np.array([x,y,(y-k)/(x-h+y-k)])


def roc_cost(roc_curve,T):
    """Calculate the minimum cost associated to an roc curve for a specified cost parameter."""
    costs=roc_curve[:,0]*T+(1-roc_curve[:, 1])*(1-T)
    return min(costs)

def area_dist(x,t):
    """Calculate the area of lesser classifiers associated with a cost of x with cost parameter t."""
    if(x<=min(t,1-t)):
        return 1-x**2/(2*t*(1-t))
    elif(x<=max(t,1-t)):
        return 1-(x-min(t,1-t)/2)/max(t,1-t)
    else:
        return (1-x)**2/(2*t*(1-t))

def roc_area(roc_curve,T):
    """Calculate the area of lesser classifiers associated to the best point of an roc curve."""
    if(T==0 or T==1):
        return 1
    return area_dist(roc_cost(roc_curve,T),T)

def base_normal_cost(roc_curve,T):
    """Calculate the baseline normalized cost of an roc curve."""
    if(T==0 or T==1):
        return 0
    return (min(T,1-T)-roc_cost(roc_curve,T))/min(T,1-T)

def base_normal_area(roc_curve,T):
    """Calculate the baseline normalized area of lesser classifiers of an roc curve."""
    if(T==0 or T==1):
        return 0
    else:
        return 1-roc_cost(roc_curve,T)**2/min(T,1-T)**2

def get_partial_case(alpha,kappa,P,N):
    """Determine the case for the feasible region in ROC space. Specifically
    1. A triangle between the precision line, y=1 and y-axis.
    2. A quadrilateral between the precision line, capacity line, y=1 and y-axis.
    3. A trinagle between the precision line, capacity line and y-axis (capacity is less than positive class).
    4. A quadrilateral between the precision line, x=1, capacity line and y-axis.
    5. A pentagon between the precision line, x=1, capacity line, y=1 and y-axis.
    """
    if(kappa<=P):
        if(alpha<=1-N/kappa):
            return 4
        else:
            return 3
    else:
        if(alpha<=1-N/kappa):
            return 5
        else:
            if(kappa>=P/alpha):
                return 1
            else:
                return 2

def get_feasible_poly(alpha,kappa,P,N,plane):
    """Get a polygon representation of the feasible region in ROC space."""
    pcase=get_partial_case(alpha,kappa,P,N)
    v_00=plane.c2p((0,0,0))
    v_01=plane.c2p((0,1,0))
    if(pcase==1):
        v_a1=plane.c2p(((1-alpha)*P/(alpha*N),1,0))
        return Polygon(v_00,v_a1,v_01)
    elif(pcase==2):
        v_ak=plane.c2p((kappa*(1-alpha)*N/(alpha*P**2+(1-alpha)*N**2),kappa*alpha*P/(alpha*P**2+(1-alpha)*N**2),0))
        v_k1=plane.c2p(((kappa-P)/N,1,0))
        return Polygon(v_00,v_ak,v_k1,v_01)
    elif(pcase==3):
        v_ak=plane.c2p((kappa*(1-alpha)*N/(alpha*P**2+(1-alpha)*N**2),kappa*alpha*P/(alpha*P**2+(1-alpha)*N**2),0))
        v_0k=plane.c2p((0,kappa/P,0))
        return Polygon(v_00,v_ak,v_0k)
    else:
        v_1a=plane.c2p((1,alpha*P/((1-alpha)*N),0))
        v_1k=plane.c2p((1,(kappa-N)/P,0))
        if(pcase==4):
            v_0k=plane.c2p((0,kappa/P,0))
            return Polygon(v_00,v_1a,v_1k,v_0k)
        else:
            v_k1=plane.c2p(((kappa-P)/N,1,0))
            return Polygon(v_00,v_1a,v_1k,v_k1,v_01)

def get_feasible_x_max(alpha,kappa,P,N):
    """Determine the maximum feasible false positive rate for plotting partial roc curves and surfaces."""
    pcase=get_partial_case(alpha,kappa,P,N)
    if(pcase==4 or pcase==5):
        return 1
    if(pcase==2 or pcase==3):
        return kappa*(1-alpha)*N/(alpha*P**2+(1-alpha)*N**2)
    else:
        return (1-alpha)*P/(alpha*N)

def get_left_partial_endpoint(alpha,P,N,t,pnt,threeD=False):
    h,k=pnt[0],pnt[1]
    if(threeD==False):
        if(cost(pnt,t)>=1-t):
            return ((1-alpha)*P*(((1-t)*pnt[1]-t*pnt[0])/(alpha*N*(1-t)-(1-alpha)*P*t)),alpha*N*(((1-t)*pnt[1]-t*pnt[0])/(alpha*N*(1-t)-(1-alpha)*P*t)),0)
        return (0,h+k-h/(1-t),0)
    else:
        if(cost(pnt,t)>=1-t):
            return ((1-alpha)*P*(((1-t)*pnt[1]-t*pnt[0])/(alpha*N*(1-t)-(1-alpha)*P*t)),alpha*N*(((1-t)*pnt[1]-t*pnt[0])/(alpha*N*(1-t)-(1-alpha)*P*t)),t)
        return (0,h+k-h/(1-t),t)

def get_right_partial_endpoint(alpha,kappa,P,N,t,pnt, threeD=False):
    """Returns the right endpoint of the isoperformance segment in the feasible region.
    Arguments:
    alpha: precision,
    kappa: capacity
    P: positive class size (must be on the same scale as kappa)
    N: negative class size
    t: cost parameter.
    pnt: point in ROC space.
    """
    if(threeD==False):
        if(t==1):
            h=pnt[0]
            if(h<=(kappa-P)/N):
                return [h,1,0]
            else:
                return [(kappa-N*h)/P,1,0]
        elif(t==0):
            k=pnt[1]
            return [min(1,k*(1-alpha)*P/(alpha*N),(kappa-k*P)/N),k,0]
        x_at=(1-alpha)*P*(((1-t)*pnt[1]-t*pnt[0])/(alpha*N*(1-t)-(1-alpha)*P*t))
        x_kt=((kappa-P*pnt[1])*(1-t)+P*t*pnt[0])/(P*t+N*(1-t))
        x_t1=pnt[0]+pnt[1]-1+(1-pnt[1])/t
        if(x_at<=pnt[0]):
            if(x_kt<=x_t1 and x_kt>=0 and (kappa-N*x_kt)/P<=1):
                return [x_kt,(kappa-N*x_kt)/P,0]
            else:
                return [x_t1,1,0]
        else:
            if(x_at<=x_kt and x_at<=x_t1 and x_at<=1):
                return [x_at,(alpha*N*x_at)/((1-alpha)*P),0]
            elif(x_kt<=x_at and x_kt<=x_t1 and x_kt>=0 and x_kt<=1):
                return [x_kt,(kappa-N*x_kt)/P,0]
            elif(x_t1<=x_at and x_t1<=x_kt and x_t1<=1):
                return [x_t1,1,0]
            else:
                return [1,t/(1-t)*(pnt[0]-1)+pnt[1],0]
    else:
        if(t==0):
            h=pnt[0]
            if(h<=(kappa-P)/N):
                return [h,1,t]
            else:
                return [(kappa-N*h)/P,1,t]
        x_at=(1-alpha)*P*(((1-t)*pnt[1]-t*pnt[0])/(alpha*N*(1-t)-(1-alpha)*P*t))
        x_kt=(P*(pnt[0]+pnt[1])-kappa)/(P-N)-((P*N*pnt[0]+P*P*pnt[1]-kappa)/(P-N))*(1/((P-N)*t+N))
        x_t1=pnt[0]+pnt[1]-1+(1-pnt[1])/t
        if(x_at<=pnt[0]):
            if(x_kt<=x_t1 and x_kt>=0):
                return [x_kt,(kappa-N*x_kt)/P,t]
            else:
                return [x_t1,1,t]
        else:
            if(x_at<=x_kt and x_at<=x_t1 and x_at<=1):
                return [x_at,(alpha*N*x_at)/((1-alpha)*P),t]
            elif(x_kt<=x_at and x_kt<=x_t1 and x_kt>=0 and x_kt<=1):
                return [x_kt,(kappa-N*x_kt)/P,t]
            elif(x_t1<=x_at and x_t1<=x_kt and x_t1<=1):
                return [x_t1,1,t]
            else:
                return [1,t/(1-t)*(pnt[0]-1)+pnt[1],t]
        


def partial_curve(roc_curve,alpha,kappa,P,N):
    """Get the portion of the roc curve in the feasible region.
    Arguments:
    roc_curve: an roc curve expressed as a DataFrame with tpr and fpr columns.
    alpha: Minimum precision.
    kappa: maximum capacity for positive predictions.
    P: Positive class size (must be on the same scale as kappa)
    N: Negative class size"""
    partial_curve=roc_curve[(roc_curve["tpr"]>=alpha*N*roc_curve["fpr"]/((1-alpha)*P)) & (roc_curve["tpr"]<=(kappa-N*roc_curve["fpr"])/P)]

    hull=ConvexHull(partial_curve.to_numpy())
    inds=hull.vertices
    return partial_curve.iloc[inds,:].sort_values(by="fpr",ascending=False).reset_index(drop=True)

def get_curve(name):
    """Return one of the ROC curves reconstructed from Edelson in Ratigan et al.'s Partial VOROS paper
    Parameter:
    name: a string representing one of these curves."""
    if(name=="NEWS"):
        return pd.read_csv("./edelson_curve_data/lightblue_roc_edelson.csv")
    elif(name=="NEWS2"):
        return pd.read_csv("./edelson_curve_data/pink_roc_edelson.csv")
    elif(name=="RI"):
        return pd.read_csv("./edelson_curve_data/purple_roc_edelson.csv")
    else:
        return "Error improper string."

def partial_subdivision(tri, poly):
    """
    Arguments: 
    tri: a triangle from get_triangles_from_partial_curve
    poly: a feasible polygon from get_feasible_poly
    """
    for pnt in poly:
        if(pnt[0]<tri[1][0] and pnt[0]>tri[2][0]):
            new_tri=[(
                tri[0],
                pnt,
                tri[1]
            ),
            (
                tri[0],
                pnt,
                tri[2]
            )]
            
    

def get_triangles_from_partial_curve(roc_curve, alpha,kappa,P,N,t_low,t_high,plane):
    """
    Divides the feasible region of ROC space into triangles for plotting.
    ---
    Arguments:
    roc_curve: a partial roc curve.
    alpha,kappa,P,N: parameters defining partial ROC space
    t_low,t_high: the upper and lower possible values of the cost parameter t.
    plane: the coordinates for plotting (should be a ThreeD axes)

    todo: update to process an entire ROC curve into a partial curve here.
    todo: update refinement below, abstracting to its own functions seems appropriate.
    """
    res=[]
    poly=[plane.p2c(pnt) for pnt in get_feasible_poly(alpha,kappa,P,N,plane).get_vertices()]
    for i in range(roc_curve.shape[0]):
        bad=np.array([roc_curve.iloc[i,0],roc_curve.iloc[i,1],0])
        if(i==0):
            next=np.array([roc_curve.iloc[i+1,0],roc_curve.iloc[i+1,1]])
            prev=np.array([0,bad[1],0])
        elif(i==roc_curve.shape[0]-1):
            prev = np.array([roc_curve.iloc[i-1,0],roc_curve.iloc[i-1,1]])
            next=np.array([0,min(1,kappa/P),0])
        else:
            next=np.array([roc_curve.iloc[i+1,0],roc_curve.iloc[i+1,1]])
            prev = np.array([roc_curve.iloc[i-1,0],roc_curve.iloc[i-1,1]])
        t_lower=(prev[1]-bad[1])/(prev[1]-bad[1]+prev[0]-bad[0])
        t_upper=(next[1]-bad[1])/(next[1]-bad[1]+next[0]-bad[0])    
        if(bad[0]<=0.00001):
            tri=[(
                bad,
                np.array(get_right_partial_endpoint(alpha, kappa, P,N,max(t_lower,t_low),bad)),
                np.array(get_right_partial_endpoint(alpha,kappa,P,N,min(t_upper,t_high),bad))
                )]
            refinement=[pnt for pnt in poly if pnt[0]<=tri[0][1][0] and pnt[0]>=tri[0][2][0]]
            refinement.sort(reverse=True, key=lambda x: x[0])
            if(refinement!=[]):
                new_tri=[]
                for i in range(len(refinement)):
                    if(i==0):
                        new_tri.append(
                            (
                            bad,
                            tri[0][1],
                            refinement[i]
                            )
                        )
                    if(i==len(refinement)-1):
                        new_tri.append(
                            [
                            bad,
                            refinement[i],
                            tri[0][2]
                            ]
                        )
                    else:
                        new_tri.append(
                            (
                                bad,
                                refinement[i],
                                refinement[i+1]
                            )
                        )
                tri=new_tri    
        elif(bad[1]==1):
            tri=[(
                bad,
                np.array(get_left_partial_endpoint(alpha,P,N,max(t_lower,t_low),bad)),
                np.array(get_left_partial_endpoint(alpha,P,N,min(t_upper,t_high),bad))
            )]
        else:
            tri=[(
                bad,
                np.array(get_right_partial_endpoint(alpha,kappa,P,N,max(t_lower,t_low),bad)),
                np.array(get_right_partial_endpoint(alpha,kappa,P,N,min(t_upper,t_high),bad))
            ),
            ]
            refinement=[pnt for pnt in poly if pnt[0]<=tri[0][1][0] and pnt[0]>=tri[0][2][0]]
            refinement.sort(reverse=True, key=lambda x: x[0])
            if(refinement!=[]):
                new_tri=[]
                for i in range(len(refinement)):
                    if(i==0):
                        new_tri.append(
                            (
                            bad,
                            tri[0][1],
                            refinement[i]
                            )
                        )
                    if(i==len(refinement)-1):
                        new_tri.append(
                            [
                            bad,
                            refinement[i],
                            tri[0][2]
                            ]
                        )
                    else:
                        new_tri.append(
                            (
                                bad,
                                refinement[i],
                                refinement[i+1]
                            )
                        )
                tri=new_tri
            tri.append((
                            bad,
                            np.array(get_left_partial_endpoint(alpha,P,N,max(t_lower,t_low),bad)),
                            np.array(get_left_partial_endpoint(alpha,P,N,min(t_upper,t_high),bad))
                        )
                    )
        for triangle in tri:
            res.append(triangle)
    return res
    